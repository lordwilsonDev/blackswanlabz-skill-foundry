#!/usr/bin/env python3
"""Read-only structural review gate. No access grants, evidence authentication or live actions."""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import re
import sys

MAX_BYTES = 1_000_000
REQUIRED_CASES = {"normal", "held_out", "missing_evidence", "authority_denied", "escalation"}
VALUES = {"love", "safety", "abundance", "growth", "transparency", "never_harm", "golden_rule"}
KINDS = {"synthetic", "live"}
MODES = {"sandbox", "supervised", "independent"}
SUPPORT = {"assisted", "unaided"}
RISK = {"routine", "supervised", "restricted"}

class Invalid(ValueError):
    pass

def require(condition, message):
    if not condition:
        raise Invalid(message)

def unique_json(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key")
        result[key] = value
    return result

def load_bytes(raw):
    require(len(raw) <= MAX_BYTES, "record exceeds size limit")
    def reject_constant(_):
        raise Invalid("invalid numeric constant")
    obj = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_json, parse_constant=reject_constant)
    require(type(obj) is dict, "root must be an object")
    return obj

def read_bytes(path):
    with Path(path).open("rb") as handle:
        return handle.read(MAX_BYTES + 1)

def nonempty(value, key):
    require(type(value) is str and bool(value.strip()) and value == value.strip() and len(value) <= 1024, f"missing/invalid {key}")
    require(value.casefold() not in {"unknown", "tbd", "pending", "none", "n/a", "null"}, f"unresolved {key}")
    return value

def val(obj, key):
    return nonempty(obj.get(key), key)

def enum(obj, key, choices):
    value = val(obj, key)
    require(value in choices, f"invalid {key}")
    return value

def date(value, key):
    value = nonempty(value, key)
    require(re.fullmatch(r"\d{4}-\d{2}-\d{2}", value) is not None, f"invalid {key} date")
    return dt.date.fromisoformat(value)

def strings(obj, key, *, allow_empty=False):
    arr = obj.get(key)
    require(type(arr) is list and (allow_empty or len(arr) > 0), f"invalid {key} list")
    out = [nonempty(x, key) for x in arr]
    require(len(out) == len(set(out)), f"duplicate {key}")
    return set(out)

def items(obj, key):
    arr = obj.get(key)
    require(type(arr) is list and all(type(x) is dict for x in arr), f"invalid {key} rows")
    return arr

def record_map(rows, key):
    result = {}
    for row in rows:
        i = val(row, key)
        require(i not in result, f"duplicate {key}")
        result[i] = row
    return result

def bind(row, c, e, digest):
    for key in ("organization_id", "task_id", "revision", "scope"):
        require(row.get(key) == c.get(key), f"attestation {key} mismatch")
    require(row.get("subject_id") == e.get("subject_id"), "attestation subject mismatch")
    require(row.get("contract_sha256") == digest, "attestation hash mismatch")
    require(row.get("mode") == e.get("mode"), "attestation mode mismatch")
    require(row.get("support_mode") == e.get("support_mode"), "attestation support mismatch")

def check(contract_bytes, evidence_bytes, as_of=None):
    """Complete record is not proof. Never returns an authorization or released state."""
    try:
        c, e = load_bytes(contract_bytes), load_bytes(evidence_bytes)
        digest = hashlib.sha256(contract_bytes).hexdigest()
        today = dt.date.today() if as_of is None else date(as_of, "as_of")
        require(c.get("schema_version") == "1.0" and e.get("schema_version") == "1.0", "unsupported schema")
        kind = enum(c, "record_kind", KINDS)
        require(enum(e, "record_kind", KINDS) == kind, "record kind mismatch")
        for key in ("organization_id", "task_id", "revision", "scope"):
            require(val(e, key) == val(c, key), f"{key} mismatch")
        require(e.get("contract_sha256") == digest, "contract bytes/hash mismatch")
        for key in ("role", "objective", "author_id", "owner_id", "backup_owner_id", "environment", "input_source", "handoff_route", "stop_rule", "fallback", "reviewer_eligibility", "approval_ref", "privacy_rule", "expected_deliverable", "visual_a_ref", "visual_b_ref"):
            val(c, key)
        require(c["owner_id"] != c["backup_owner_id"], "owner and backup must differ")
        require(c.get("contract_status") == "OWNER_CONFIRMED", "contract not owner confirmed")
        require(c.get("revoked") is False and e.get("revoked") is False, "revoked or unknown revocation")
        approved = date(c.get("approved_on"), "approved_on")
        expires = date(c.get("expires_on"), "expires_on")
        require(approved <= today <= expires, "contract is stale, future or expired")
        risk = enum(c, "risk", RISK)
        mode = enum(e, "mode", MODES)
        support = enum(e, "support_mode", SUPPORT)
        require(mode in strings(c, "permitted_modes") <= MODES, "mode not allowed")
        require(support in strings(c, "permitted_support_modes") <= SUPPORT, "support mode not allowed")
        require(risk != "restricted" or mode == "sandbox", "restricted task cannot leave sandbox")
        require(risk != "supervised" or mode != "independent", "supervised task cannot be independent")
        require(not (strings(c, "allowed_actions") & strings(c, "forbidden_actions")), "contradictory action scope")
        strings(c, "source_refs")
        prereqs = strings(c, "prerequisite_ids", allow_empty=True)
        subject = val(e, "subject_id")
        reviewer = val(e, "reviewer_id")
        require(reviewer not in {subject, c["author_id"]}, "reviewer must be independent of learner/author")
        require(subject != c["owner_id"], "learner cannot own approval")
        val(e, "learner_consent_ref")
        val(e, "reviewer_qualification_ref")
        val(e, "teach_back_ref")
        val(e, "accessibility_path_ref")
        val(e, "learning_plan_ref")
        require(e.get("open_blockers") == [], "open or unknown blockers")
        require(e.get("teach_back_pass") is True, "teach-back not passed")
        require(e.get("scope_and_stop_understood") is True, "scope/stop understanding missing")
        pmap = record_map(items(e, "prerequisite_evidence"), "prerequisite_id")
        require(set(pmap) == prereqs, "prerequisite coverage mismatch")
        evidence_refs = set()
        for p in pmap.values():
            require(p.get("confirmed") is True, "prerequisite unconfirmed")
            ref = val(p, "evidence_ref")
            require(ref not in evidence_refs, "duplicate evidence reference")
            evidence_refs.add(ref)
        cases = record_map(items(c, "required_cases"), "case_id")
        require(len(cases) >= 5, "insufficient cases")
        kinds = {enum(x, "kind", REQUIRED_CASES) for x in cases.values()}
        require(kinds == REQUIRED_CASES, "normal/held-out/negative/exception coverage incomplete")
        results = record_map(items(e, "case_results"), "case_id")
        require(set(cases) == set(results), "case result coverage mismatch")
        latest = approved
        for key, case in cases.items():
            val(case, "expected_code")
            val(case, "check_source")
            val(case, "criterion")
            row = results[key]
            require(val(row, "observed_code") == case["expected_code"], "observed outcome mismatch")
            require(row.get("status") == "PASS", "case did not pass")
            require(row.get("reviewer_id") == reviewer, "case reviewer mismatch")
            require(row.get("support_mode") == support, "case support mismatch")
            require(row.get("mode") == mode, "case scope/mode mismatch")
            when = date(row.get("observed_on"), "observed_on")
            require(approved <= when <= today, "case date stale or future")
            latest = max(latest, when)
            ref = val(row, "evidence_ref")
            require(ref not in evidence_refs, "duplicate evidence reference")
            evidence_refs.add(ref)
        vals = record_map(items(e, "values_attestations"), "principle")
        require(set(vals) == VALUES, "all seven value attestations required")
        for row in vals.values():
            require(row.get("confirmed") is True, "value gate unresolved")
            val(row, "evidence_ref")
        approvals = record_map(items(e, "attestations"), "kind")
        require(set(approvals) == {"learner_consent", "independent_review", "owner_decision", "access_check"}, "required attestations missing or extra")
        actors = {}
        decision_refs = set()
        for key, row in approvals.items():
            bind(row, c, e, digest)
            require(row.get("decision") == "CONFIRMED", "attestation unresolved")
            when = date(row.get("signed_on"), "signed_on")
            end = date(row.get("valid_until"), "valid_until")
            require(approved <= when <= today <= end <= expires, "attestation expired/future/wrong date")
            if key in {"independent_review", "owner_decision", "access_check"}:
                require(when >= latest, "approval predates case results")
            else:
                require(when <= min(date(x["observed_on"], "observed_on") for x in results.values()), "consent postdates practice")
            ref = val(row, "receipt_ref")
            require(ref not in decision_refs, "duplicate attestation receipt")
            decision_refs.add(ref)
            actors[key] = val(row, "actor_id")
        require(actors["learner_consent"] == subject, "wrong learner consent")
        require(actors["independent_review"] == reviewer, "wrong reviewer")
        require(actors["owner_decision"] == c["owner_id"], "wrong process owner")
        require(actors["access_check"] not in {subject, reviewer, c["author_id"], c["owner_id"]}, "access authority not separately identified")
        require(actors["owner_decision"] != reviewer, "owner and reviewer must be distinct")
        return {"status": "SYNTHETIC_RECORD_COMPLETE" if kind == "synthetic" else "RECORD_COMPLETE_FOR_HUMAN_REVIEW",
                "task_id": c["task_id"], "contract_sha256": digest, "case_count": len(cases),
                "as_of": today.isoformat(), "authorized": False,
                "limitation": "Structural consistency only; human evidence, identity, qualification, consent, and actual authorization remain unverified."}
    except (Invalid, ValueError, UnicodeError, TypeError, KeyError, RecursionError, OverflowError) as exc:
        # Deliberately avoid emitting source data from arbitrary parser errors.
        return {"status": "HOLD", "authorized": False, "reason": str(exc) if isinstance(exc, Invalid) else "malformed or invalid record"}

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("contract")
    ap.add_argument("evidence")
    ap.add_argument("--as-of", help="explicit date for historical/synthetic replay; not live authorization")
    args = ap.parse_args()
    try:
        result = check(read_bytes(args.contract), read_bytes(args.evidence), args.as_of)
    except OSError:
        result = {"status": "HOLD", "authorized": False, "reason": "record unavailable"}
    print(json.dumps(result, indent=2, sort_keys=True))
    return 1 if result["status"] == "HOLD" else 0

if __name__ == "__main__":
    sys.exit(main())
