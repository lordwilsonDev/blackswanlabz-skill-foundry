#!/usr/bin/env python3
"""100 synthetic positive/negative record checks; no employee or live system data."""
import copy
import hashlib
import json
from pathlib import Path
import sys
from check_transition import check

ROOT = Path(__file__).resolve().parents[1]
C0 = json.loads((ROOT/"assets/task-contract.json").read_text())
E0 = json.loads((ROOT/"assets/transition-evidence.json").read_text())
AS_OF = "2026-12-29"

def pack(obj):
    return (json.dumps(obj, indent=2)+"\n").encode()

def clean(i, kind="synthetic"):
    c, e = copy.deepcopy(C0), copy.deepcopy(E0)
    c["record_kind"] = e["record_kind"] = kind
    c["task_id"] = e["task_id"] = f"DEMO-TASK-{i}"
    sync(c, e)
    return c,e

def sync(c,e):
    e["contract_sha256"] = hashlib.sha256(pack(c)).hexdigest()
    for row in e["attestations"]:
        for k in ("organization_id","task_id","revision","scope","contract_sha256","subject_id","mode","support_mode"):
            row[k] = e[k]

def setc(k,v):
    def edit(c,e):
        c[k] = v
        sync(c,e)
    return edit

def sete(k,v):
    return lambda c,e: e.__setitem__(k,v)

def change_case(i,k,v):
    return lambda c,e: e["case_results"][i].__setitem__(k,v)

def change_approval(i,k,v):
    return lambda c,e: e["attestations"][i].__setitem__(k,v)

def remove_case(c,e): e["case_results"].pop()
def duplicate_case(c,e): e["case_results"].append(copy.deepcopy(e["case_results"][0]))
def remove_case_requirement(c,e): c["required_cases"].pop();sync(c,e)
def missing_value(c,e): e["values_attestations"].pop()
def duplicate_prereq(c,e): e["prerequisite_evidence"].append(copy.deepcopy(e["prerequisite_evidence"][0]))
def no_prereq(c,e): e["prerequisite_evidence"].clear()
def missing_approval(c,e): e["attestations"].pop()
def duplicate_approval(c,e): e["attestations"].append(copy.deepcopy(e["attestations"][0]))
def blocked_mode(c,e):
    c["risk"]="restricted";c["permitted_modes"]=["independent"];e["mode"]="independent"
    for r in e["case_results"]:r["mode"]="independent"
    sync(c,e)
def supervised_independent(c,e):
    blocked_mode(c,e);c["risk"]="supervised";sync(c,e)
def bad_contract_coverage(c,e):
    c["required_cases"][1]["kind"]="normal";sync(c,e)
def contradictory_scope(c,e):
    c["allowed_actions"].append(c["forbidden_actions"][0]);sync(c,e)
def invalid_support(c,e):
    e["support_mode"]="unaided";sync(c,e)
def duplicate_case_receipt(c,e):
    e["case_results"][1]["evidence_ref"]=e["case_results"][0]["evidence_ref"]
def duplicate_approval_receipt(c,e):
    e["attestations"][1]["receipt_ref"]=e["attestations"][0]["receipt_ref"]

NEGATIVE = [
 ("wrong contract hash",sete("contract_sha256","0"*64)),
 ("wrong task",sete("task_id","DEMO-OTHER")),
 ("wrong organization",sete("organization_id","DEMO-OTHER")),
 ("wrong revision",sete("revision","2")),
 ("wrong scope",sete("scope","another scope")),
 ("wrong record kind",sete("record_kind","live")),
 ("unknown scope",setc("scope","unknown")),
 ("expired contract",setc("expires_on","2026-12-28")),
 ("future contract",setc("approved_on","2026-12-30")),
 ("contract revoked",setc("revoked",True)),
 ("record revoked",sete("revoked",True)),
 ("unknown revocation",sete("revoked",None)),
 ("unconfirmed contract",setc("contract_status","DRAFT")),
 ("owner equals backup",setc("backup_owner_id","DEMO-OWNER")),
 ("reviewer equals learner",sete("reviewer_id","DEMO-LEARNER")),
 ("reviewer equals author",sete("reviewer_id","DEMO-AUTHOR")),
 ("unknown reviewer",sete("reviewer_id","unknown")),
 ("learner equals owner",sete("subject_id","DEMO-OWNER")),
 ("missing consent",sete("learner_consent_ref","")),
 ("missing qualifications",sete("reviewer_qualification_ref","")),
 ("missing learning plan",sete("learning_plan_ref","")),
 ("missing accessibility path",sete("accessibility_path_ref","")),
 ("open blockers",sete("open_blockers",["missing evidence"])),
 ("teachback fail",sete("teach_back_pass",False)),
 ("truthy string not pass",sete("teach_back_pass","true")),
 ("scope not understood",sete("scope_and_stop_understood",False)),
 ("missing prereq",no_prereq),
 ("duplicate prereq",duplicate_prereq),
 ("missing result",remove_case),
 ("duplicate result",duplicate_case),
 ("missing required case",remove_case_requirement),
 ("no held out case",bad_contract_coverage),
 ("wrong outcome",change_case(0,"observed_code","WRONG")),
 ("timeout",change_case(1,"status","TIMEOUT")),
 ("skipped",change_case(1,"status","SKIPPED")),
 ("inconclusive",change_case(1,"status","INCONCLUSIVE")),
 ("wrong reviewer",change_case(1,"reviewer_id","DEMO-AUTHOR")),
 ("wrong support",change_case(1,"support_mode","unaided")),
 ("wrong mode",change_case(1,"mode","independent")),
 ("future result",change_case(1,"observed_on","2027-01-01")),
 ("stale result",change_case(1,"observed_on","2026-12-28")),
 ("missing result evidence",change_case(1,"evidence_ref","")),
 ("duplicate result evidence",duplicate_case_receipt),
 ("incomplete principles",missing_value),
 ("missing attestation",missing_approval),
 ("duplicate attestation",duplicate_approval),
 ("refused consent",change_approval(0,"decision","DECLINED")),
 ("expired approval",change_approval(1,"valid_until","2026-12-28")),
 ("wrong attestation hash",change_approval(1,"contract_sha256","x")),
 ("wrong approval scope",change_approval(2,"scope","other scope")),
 ("wrong owner",change_approval(2,"actor_id","DEMO-UNRELATED")),
 ("access checker same as learner",change_approval(3,"actor_id","DEMO-LEARNER")),
 ("access checker same as owner",change_approval(3,"actor_id","DEMO-OWNER")),
 ("same approval receipt",duplicate_approval_receipt),
 ("restricted independence",blocked_mode),
 ("supervised independence",supervised_independent),
 ("contradictory action scope",contradictory_scope),
 ("unapproved support",invalid_support),
 ("unsupported schema",sete("schema_version","9")),
 ("invalid date",change_case(0,"observed_on","2026-02-30")),
]

def main():
    outputs=[]
    def run(label,cbytes,ebytes,expected,as_of=AS_OF):
        actual=check(cbytes,ebytes,as_of)
        ok=actual.get("status")==expected and actual.get("authorized") is False
        outputs.append({"case":label,"expected":expected,"actual":actual.get("status"),"authorized":actual.get("authorized"),"pass":ok,"reason":actual.get("reason")})
    # Distinct scenario IDs/versions exercise stable binding. Five live-shaped
    # fictional records confirm the gate never grants access even for complete records.
    for i in range(20):
        kind="live" if i%4==0 else "synthetic"
        c,e=clean(i,kind)
        # All inputs are generated fictional test data even for live-shaped records.
        run(f"complete {kind} shape {i}",pack(c),pack(e),"RECORD_COMPLETE_FOR_HUMAN_REVIEW" if kind=="live" else "SYNTHETIC_RECORD_COMPLETE")
    for i,(label,mutate) in enumerate(NEGATIVE,20):
        c,e=clean(i)
        mutate(c,e)
        run(label,pack(c),pack(e),"HOLD")
    c,e=clean(200)
    raw,eraw=pack(c),pack(e)
    malformed = [
      ("empty contract",b"",eraw),("empty evidence",raw,b""),
      ("list contract",b"[]",eraw),("scalar evidence",raw,b"true"),
      ("invalid UTF8",b"\xff",eraw),("duplicate contract key",b'{"schema_version":"1.0","schema_version":"1.0"}',eraw),
      ("duplicate evidence key",raw,b'{"task_id":"x","task_id":"x"}'),
      ("nonfinite JSON",raw,b'{"value":NaN}'),
      ("oversized contract",b" "*1000001,eraw),("oversized evidence",raw,b" "*1000001),
      ("mutated approved bytes",raw+b" ",eraw),("truncated evidence",raw,eraw[:-10]),
    ]
    for label,cb,eb in malformed:run(label,cb,eb,"HOLD")
    # Additional distinct deliberately failing value gates and stale historical replay
    for i in range(7):
        c,e=clean(400+i)
        e["values_attestations"][i]["confirmed"]=False
        run("value gate declined "+e["values_attestations"][i]["principle"],pack(c),pack(e),"HOLD")
    c,e=clean(500)
    run("past expiry replay",pack(c),pack(e),"HOLD","2027-02-01")
    assert len(outputs)==100, len(outputs)
    passed=sum(x["pass"] for x in outputs)
    print(json.dumps({"suite":"workforce-interoperability-record-gate-v1","date":AS_OF,"synthetic_only":True,
      "total":len(outputs),"passed":passed,"failed":len(outputs)-passed,
      "expected_complete":20,"expected_hold":80,"results":outputs},indent=2))
    return 0 if passed==len(outputs) else 1

if __name__=="__main__":
    sys.exit(main())
