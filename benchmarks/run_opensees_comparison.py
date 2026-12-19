"""Optional OpenSeesPy comparison for BM005/BM006.

Run after installing requirements-opensees.txt:
    python -m benchmarks.run_opensees_comparison

This script intentionally exits as NOT RUN if OpenSeesPy is unavailable. It does
not relabel the existing NumPy cross-check as OpenSees validation.
"""
from __future__ import annotations
import json
from pathlib import Path

try:
    import openseespy.opensees as ops
except ImportError:
    result={"status":"NOT_RUN","reason":"OpenSeesPy is not installed in this environment.","install":"pip install -r requirements-opensees.txt","benchmarks":["BM005","BM006"]}
    Path(__file__).with_name("opensees_comparison_results.json").write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))
    raise SystemExit(0)

from benchmarks.run_benchmarks import frame_model
from lode.analysis.frame2d import analyse_frame_2d


def run_case(case_id, loads):
    nodes,members,supports=frame_model()
    ops.wipe(); ops.model("basic","-ndm",2,"-ndf",3)
    # Deterministic integer node tags for repeatability.
    node_tag={n["id"]:i+1 for i,n in enumerate(nodes)}
    for n in nodes: ops.node(node_tag[n["id"]],n["x_m"],n["y_m"])
    for nid,flags in supports.items(): ops.fix(node_tag[nid],*(1 if x else 0 for x in flags))
    ops.geomTransf("Linear",1)
    for i,m in enumerate(members,1): ops.element("elasticBeamColumn",i,node_tag[m["i"]],node_tag[m["j"]],m["A_m2"],m["E_kN_m2"],m["I_m4"],1)
    ops.timeSeries("Linear",1); ops.pattern("Plain",1,1)
    for nid,vec in loads.items(): ops.load(node_tag[nid],*vec)
    ops.system("BandGeneral"); ops.numberer("RCM"); ops.constraints("Plain"); ops.integrator("LoadControl",1.0); ops.algorithm("Linear"); ops.analysis("Static")
    code=ops.analyze(1)
    if code!=0: return {"id":case_id,"status":"FAIL","reason":f"OpenSees analyze returned {code}"}
    ops.reactions()
    atlas=analyse_frame_2d(nodes,members,supports,loads)
    atlas_nodes={n["node_id"]:n for n in atlas["nodes"]}
    comparisons=[]
    for n in nodes:
        tag=node_tag[n["id"]]; a=atlas_nodes[n["id"]]
        for dof,key in [(1,"ux_mm"),(2,"uy_mm")]:
            ov=ops.nodeDisp(tag,dof)*1000.0; av=a[key]
            comparisons.append({"node":n["id"],"output":key,"opensees":ov,"atlas":av,"abs_error":abs(ov-av)})
        if n["id"] in supports:
            for dof,key in [(1,"reaction_Fx_kN"),(2,"reaction_Fy_kN"),(3,"reaction_Mz_kNm")]:
                ov=ops.nodeReaction(tag,dof); av=a[key]
                comparisons.append({"node":n["id"],"output":key,"opensees":ov,"atlas":av,"abs_error":abs(ov-av)})
    max_abs=max((x["abs_error"] for x in comparisons),default=0.0)
    max_rel=max((x["abs_error"]/max(1.0,abs(x["opensees"])) for x in comparisons),default=0.0)
    return {"id":case_id,"status":"PASS" if max_abs<1e-6 else "REVIEW_REQUIRED","method":"OpenSeesPy elasticBeamColumn, Linear transformation, linear static; same node/member geometry and nodal loads","max_abs_difference":max_abs,"max_relative_difference":max_rel,"comparisons":comparisons}


def main():
    results=[run_case("BM005",{"TM":[0,-20,0]}),run_case("BM006",{"TL":[20,0,0]})]
    result={"status":"PASS" if all(x["status"]=="PASS" for x in results) else "REVIEW_REQUIRED","tool":"OpenSeesPy","results":results,"tolerance":"absolute displacement/reaction difference < 1e-6 in the benchmark units"}
    Path(__file__).with_name("opensees_comparison_results.json").write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))
    ops.wipe()

if __name__=="__main__": main()
