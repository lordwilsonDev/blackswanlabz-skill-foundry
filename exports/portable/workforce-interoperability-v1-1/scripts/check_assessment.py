#!/usr/bin/env python3
"""Read-only combined transition and per-task assessment record gate; never authorizes."""
import argparse
import datetime as dt
import hashlib
import json
import sys
from check_transition import (check, read_bytes, load_bytes, val, enum, date,
                              record_map, items, Invalid, require)

DIMENSIONS = {"understanding", "execution", "failure_recognition", "recovery", "transfer"}
BIND = ("organization_id","task_id","revision","scope","contract_sha256","subject_id","mode","support_mode")

def check_assessment(contract_bytes, transition_bytes, plan_bytes, result_bytes, as_of=None):
    prior = check(contract_bytes, transition_bytes, as_of)
    if prior["status"] == "HOLD":
        return {"status":"HOLD","authorized":False,"reason":"transition gate: "+prior["reason"]}
    try:
        c,e,p,r = [load_bytes(x) for x in (contract_bytes,transition_bytes,plan_bytes,result_bytes)]
        today = dt.date.today() if as_of is None else date(as_of,"as_of")
        scope_kind = c["record_kind"]
        require(p.get("schema_version") == r.get("schema_version") == "1.1", "assessment schema mismatch")
        require(p.get("record_kind") == r.get("record_kind") == scope_kind,"assessment kind mismatch")
        for k in BIND:
            require(val(p,k) == val(r,k) == val(e,k), f"assessment {k} mismatch")
        for k in ("assessment_id","assessment_revision"):
            require(val(p,k) == val(r,k),f"{k} mismatch")
        phash=hashlib.sha256(plan_bytes).hexdigest()
        require(r.get("assessment_plan_sha256")==phash,"frozen assessment plan hash mismatch")
        require(r.get("transition_evidence_sha256")==hashlib.sha256(transition_bytes).hexdigest(),"transition evidence hash mismatch")
        require(p.get("status")=="OWNER_CONFIRMED","assessment not owner confirmed")
        require(p.get("revoked") is False and r.get("revoked") is False,"assessment revoked or unknown")
        require(val(p,"approved_by")==c["owner_id"],"wrong assessment owner")
        reviewer=val(r,"reviewer_id")
        require(reviewer==e["reviewer_id"] and reviewer not in {val(p,"plan_author_id"),e["subject_id"],c["owner_id"]},"assessment reviewer not independent")
        val(p,"approval_ref"); val(p,"criteria_source_ref"); val(p,"accessible_assessment_ref")
        val(r,"attempt_history_ref"); val(r,"reviewer_decision_ref")
        require(r.get("stage")=="FULL","screening alone cannot satisfy full assessment")
        require(r.get("overall_decision")=="PASS","assessment decision is not PASS")
        require(r.get("open_blockers")==[],"assessment has open/unknown blockers")
        require(r.get("critical_error") is False,"critical error or unknown")
        screen=enum(r,"screen_status",{"SCREEN_PASSED","LEARNING_GAP","HOLD","NOT_RUN"})
        require(screen not in {"HOLD","NOT_RUN"},"screen not completed or held")
        val(r,"screen_evidence_ref")
        if screen=="LEARNING_GAP":val(r,"remediation_ref")
        cls=enum(p,"assessment_class",{"public_practice","private_approved"})
        require(scope_kind=="synthetic" or cls=="private_approved","public practice cannot qualify live rows")
        created=date(p.get("approved_on"),"plan_approved_on")
        expires=date(p.get("expires_on"),"plan_expires_on")
        require(date(c["approved_on"],"contract_approved_on")<=created<=today<=expires<=date(c["expires_on"],"contract_expires_on"),"assessment plan expired/future/wrong scope")
        tested = record_map(items(p,"checks"),"check_id")
        require(len(tested)==5 and {enum(x,"dimension",DIMENSIONS) for x in tested.values()}==DIMENSIONS,"exact five assessment dimensions required")
        observed=record_map(items(r,"check_results"),"check_id")
        require(set(tested)==set(observed),"missing, extra or wrong assessment check results")
        refs=set()
        variants=set()
        latest=created
        earliest=today
        for i,test in tested.items():
            val(test,"criterion");val(test,"expected_code");val(test,"source_ref")
            variant=val(test,"variant_id")
            require(variant not in variants,"duplicate assessment variant")
            variants.add(variant)
            row=observed[i]
            require(val(row,"variant_id")==variant,"wrong assessment variant")
            require(row.get("status")=="PASS","assessment check not PASS")
            require(row.get("critical_error") is False,"critical assessment error/unknown")
            require(val(row,"observed_code")==test["expected_code"],"assessment outcome mismatch")
            val(row,"observed_output_summary")
            require(row.get("reviewer_id")==reviewer,"wrong assessment check reviewer")
            require(row.get("mode")==e["mode"] and row.get("support_mode")==e["support_mode"],"assessment check mode mismatch")
            when=date(row.get("observed_on"),"assessment_observed_on")
            require(created<=when<=today,"assessment check stale/future")
            latest=max(latest,when);earliest=min(earliest,when)
            ref=val(row,"evidence_ref")
            require(ref not in refs,"duplicate assessment evidence reference")
            refs.add(ref)
            if test["dimension"]=="transfer":
                # A public practice variant can demonstrate schema behavior but is never unseen.
                if cls=="private_approved":
                    require(test.get("previously_disclosed") is False and row.get("exposure_check_pass") is True,"transfer variant disclosed/unknown")
                    val(test,"private_variant_ref");val(row,"exposure_check_ref")
                else:
                    require(scope_kind=="synthetic","public transfer only supported in synthetic examples")
        review_date=date(r.get("reviewed_on"),"assessment_reviewed_on")
        require(latest<=review_date<=today,"assessment review predates results/future")
        approvals=record_map(items(e,"attestations"),"kind")
        require(date(approvals["learner_consent"]["signed_on"],"consent_date")<=earliest,"consent postdates assessment")
        for k in ("independent_review","owner_decision","access_check"):
            require(date(approvals[k]["signed_on"],"transition_approval_date")>=review_date,"transition approval predates assessment review")
        return {"status":"SYNTHETIC_ASSESSMENT_RECORD_COMPLETE" if scope_kind=="synthetic" else "ASSESSMENT_RECORD_COMPLETE_FOR_HUMAN_REVIEW",
                "authorized":False,"screen_status":screen,"checks":5,"assessment_id":p["assessment_id"],
                "task_id":p["task_id"],"assessment_plan_sha256":phash,"as_of":today.isoformat(),
                "limitation":"Structural record consistency only. Requires qualified human verification of actual evidence, competence, identity, consent, current authority and private unseen case."}
    except (Invalid, ValueError, UnicodeError, TypeError, KeyError, RecursionError, OverflowError) as exc:
        return {"status":"HOLD","authorized":False,"reason":str(exc) if isinstance(exc,Invalid) else "malformed or invalid assessment record"}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for k in ("contract","transition","plan","result"):ap.add_argument(k)
    ap.add_argument("--as-of")
    a=ap.parse_args()
    try:
        out=check_assessment(*(read_bytes(getattr(a,k)) for k in ("contract","transition","plan","result")),a.as_of)
    except OSError:
        out={"status":"HOLD","authorized":False,"reason":"record unavailable"}
    print(json.dumps(out,indent=2,sort_keys=True))
    return 1 if out["status"]=="HOLD" else 0
if __name__=="__main__":
    sys.exit(main())
