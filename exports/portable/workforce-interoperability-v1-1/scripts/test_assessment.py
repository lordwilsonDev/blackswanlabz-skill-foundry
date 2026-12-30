#!/usr/bin/env python3
"""Synthetic checks for combined assessment gate. No real workers or actions."""
import copy
import hashlib
import json
import sys
from pathlib import Path
from check_assessment import check_assessment

ROOT=Path(__file__).resolve().parents[1]/"assets"
FILES=["task-contract.json","transition-evidence.json","assessment-plan.json","assessment-result.json"]
ORIGINAL=[json.loads((ROOT/f).read_text()) for f in FILES]
ASOF="2026-12-29"
def pack(o):return (json.dumps(o,indent=2)+"\n").encode()
def sha(o):return hashlib.sha256(pack(o)).hexdigest()
def sync(c,e,p,r):
    e["contract_sha256"]=sha(c)
    for a in e["attestations"]:a["contract_sha256"]=e["contract_sha256"]
    for o in (p,r):
        for k in ("organization_id","task_id","revision","scope","contract_sha256","subject_id","mode","support_mode"):
            o[k]=e[k]
        o["record_kind"]=e["record_kind"]
    r["assessment_plan_sha256"]=sha(p)
    r["transition_evidence_sha256"]=sha(e)
def clone(kind="synthetic"):
    c,e,p,r=copy.deepcopy(ORIGINAL)
    c["record_kind"]=e["record_kind"]=kind
    if kind=="live":
        p["assessment_class"]="private_approved"
        p["checks"][-1]["previously_disclosed"]=False
        p["checks"][-1]["private_variant_ref"]="DEMO-PRIVATE-VARIANT"
        r["check_results"][-1]["exposure_check_pass"]=True
        r["check_results"][-1]["exposure_check_ref"]="DEMO-EXPOSURE"
    sync(c,e,p,r)
    return [c,e,p,r]
def change(idx,k,v,rebind=False):
    def f(q):
        q[idx][k]=v
        if rebind:sync(*q)
    return f
def change_row(idx,arr,i,k,v,rebind=False):
    def f(q):
        q[idx][arr][i][k]=v
        if rebind:sync(*q)
    return f
def remove(idx,arr):
    return lambda q:q[idx][arr].pop()
def dup(idx,arr):
    return lambda q:q[idx][arr].append(copy.deepcopy(q[idx][arr][0]))
def plan_missing(q):q[2]["checks"].pop();sync(*q)
def plan_dup(q):q[2]["checks"].append(copy.deepcopy(q[2]["checks"][0]));sync(*q)
def plan_wrong_dim(q):q[2]["checks"][4]["dimension"]="execution";sync(*q)
def plan_dup_var(q):q[2]["checks"][4]["variant_id"]=q[2]["checks"][0]["variant_id"];sync(*q)
def approval_before(q):q[1]["attestations"][2]["signed_on"]="2026-12-29";q[3]["reviewed_on"]="2026-12-30";sync(*q)
def old_screen(q):q[3]["screen_status"]="LEARNING_GAP"
def live_public(q):q[2]["assessment_class"]="public_practice";sync(*q)
def no_private_variant(q):q[2]["checks"][-1].pop("private_variant_ref");sync(*q)
def missing_exposure(q):q[3]["check_results"][-1].pop("exposure_check_ref")
def false_value(q):q[1]["values_attestations"][0]["confirmed"]=False;sync(*q)
def altered_contract(q):q[0]["objective"]="different content"
def second_actor(q):q[2]["plan_author_id"]=q[3]["reviewer_id"];sync(*q)
def duplicate_evidence(q):q[3]["check_results"][1]["evidence_ref"]=q[3]["check_results"][0]["evidence_ref"]

CASES=[
 ("screen only",change(3,"stage","SCREEN")),
 ("screen not run",change(3,"screen_status","NOT_RUN")),
 ("screen held",change(3,"screen_status","HOLD")),
 ("learning gap without remediation",old_screen),
 ("missing screen evidence",change(3,"screen_evidence_ref","")),
 ("missing dimension",plan_missing),
 ("duplicate required check",plan_dup),
 ("wrong dimensions",plan_wrong_dim),
 ("duplicated variant",plan_dup_var),
 ("missing result",remove(3,"check_results")),
 ("duplicated result",dup(3,"check_results")),
 ("wrong task id",change(3,"task_id","OTHER")),
 ("wrong organization",change(3,"organization_id","OTHER")),
 ("wrong person",change(3,"subject_id","OTHER")),
 ("wrong scope",change(3,"scope","OTHER")),
 ("wrong contract revision",change(3,"revision","2")),
 ("wrong contract hash",change(3,"contract_sha256","bad")),
 ("wrong plan hash",change(3,"assessment_plan_sha256","bad")),
 ("wrong transition hash",change(3,"transition_evidence_sha256","bad")),
 ("wrong assessment id",change(3,"assessment_id","OTHER")),
 ("wrong assessment revision",change(3,"assessment_revision","2")),
 ("wrong plan owner",change(2,"approved_by","OTHER",True)),
 ("unconfirmed plan",change(2,"status","DRAFT",True)),
 ("revoked plan",change(2,"revoked",True,True)),
 ("revoked result",change(3,"revoked",True)),
 ("unknown revocation",change(3,"revoked",None)),
 ("expired plan",change(2,"expires_on","2026-12-28",True)),
 ("future plan",change(2,"approved_on","2026-12-30",True)),
 ("plan author acts as reviewer",second_actor),
 ("wrong reviewer",change(3,"reviewer_id","OTHER")),
 ("wrong observed reviewer",change_row(3,"check_results",1,"reviewer_id","OTHER")),
 ("wrong actual",change_row(3,"check_results",0,"observed_code","WRONG")),
 ("wrong variant",change_row(3,"check_results",0,"variant_id","OTHER")),
 ("check fail",change_row(3,"check_results",0,"status","FAIL")),
 ("check skipped",change_row(3,"check_results",0,"status","NOT_RUN")),
 ("critical error",change_row(3,"check_results",0,"critical_error",True)),
 ("unknown critical error",change_row(3,"check_results",0,"critical_error",None)),
 ("overall critical error",change(3,"critical_error",True)),
 ("missing evidence",change_row(3,"check_results",1,"evidence_ref","")),
 ("duplicate evidence",duplicate_evidence),
 ("missing observed output",change_row(3,"check_results",1,"observed_output_summary","")),
 ("wrong support",change_row(3,"check_results",1,"support_mode","unaided")),
 ("wrong mode",change_row(3,"check_results",1,"mode","independent")),
 ("old observation",change_row(3,"check_results",1,"observed_on","2026-12-28")),
 ("future observation",change_row(3,"check_results",1,"observed_on","2026-12-30")),
 ("open blockers",change(3,"open_blockers",["source conflict"])),
 ("missing attempt record",change(3,"attempt_history_ref","")),
 ("wrong review date",change(3,"reviewed_on","2026-12-28")),
 ("overall hold",change(3,"overall_decision","HOLD")),
 ("changed contract",altered_contract),
 ("prior transition values gate fails",false_value),
 ("public practice for live-shaped record",live_public,"live"),
 ("known exposed transfer",change_row(2,"checks",4,"previously_disclosed",True,True),"live"),
 ("unknown exposure",change_row(3,"check_results",4,"exposure_check_pass",None),"live"),
 ("missing private transfer ref",no_private_variant,"live"),
 ("missing exposure record",missing_exposure,"live"),
]
def main():
    rows=[]
    def run(label,payload,expected,asof=ASOF):
        out=check_assessment(*payload,asof)
        rows.append({"case":label,"expected":expected,"actual":out["status"],"authorized":out["authorized"],"pass":out["status"]==expected and out["authorized"] is False,"reason":out.get("reason")})
    q=clone();run("public synthetic practice",list(map(pack,q)),"SYNTHETIC_ASSESSMENT_RECORD_COMPLETE")
    q=clone("live");run("private live-shaped fictional",list(map(pack,q)),"ASSESSMENT_RECORD_COMPLETE_FOR_HUMAN_REVIEW")
    q=clone();q[3]["screen_status"]="LEARNING_GAP";q[3]["remediation_ref"]="DEMO-REMEDIATION";run("documented remediation",list(map(pack,q)),"SYNTHETIC_ASSESSMENT_RECORD_COMPLETE")
    for item in CASES:
        name,mutate,*kind=item
        q=clone(kind[0] if kind else "synthetic");mutate(q);run(name,list(map(pack,q)),"HOLD")
    q=list(map(pack,clone()))
    q[2]=b'{"schema_version":"1.1","schema_version":"1.1"}';run("duplicate JSON key",q,"HOLD")
    q=list(map(pack,clone()));q[3]=b"";run("missing result bytes",q,"HOLD")
    q=list(map(pack,clone()));q[2]+=b" ";run("changed exact plan bytes",q,"HOLD")
    q=list(map(pack,clone()));run("expired replay",q,"HOLD","2027-02-01")
    q=clone();approval_before(q);run("owner/access approval before new assessment",list(map(pack,q)),"HOLD","2026-12-30")
    passed=sum(row["pass"] for row in rows)
    print(json.dumps({"suite":"task-assessment-v1.1","synthetic_only":True,"total":len(rows),"passed":passed,"failed":len(rows)-passed,"complete_controls":3,"hold_controls":len(rows)-3,"results":rows},indent=2))
    return 0 if passed==len(rows) else 1
if __name__=="__main__":sys.exit(main())
