import math
import pytest
from lode.analysis.frame_model import build_regular_frame
from lode.analysis.frame2d import analyse_frame_2d


def test_generated_frame_has_expected_connectivity_and_properties():
    model = build_regular_frame(2, 2, 4, 3, 225, 450, 300, 300, 25)
    assert len(model['nodes']) == 9
    assert len(model['members']) == 10  # 4 floor/roof beam segments + 6 column segments
    assert [m['id'] for m in model['members'] if m['type']=='Beam'] == ['B1_1','B1_2','B2_1','B2_2']
    assert len(model['supports']) == 3
    assert all(m['A_m2'] > 0 and m['I_m4'] > 0 for m in model['members'])


def test_cantilever_column_matches_closed_form_tip_displacement_and_reactions():
    nodes = [{'id':'A','x_m':0,'y_m':0},{'id':'B','x_m':0,'y_m':3}]
    members = [{'id':'C1','i':'A','j':'B','E_kN_m2':200_000_000,'A_m2':0.01,'I_m4':0.0001}]
    r = analyse_frame_2d(nodes, members, {'A':[True,True,True]}, {'B':[10,0,0]})
    top = next(n for n in r['nodes'] if n['node_id']=='B')
    base = next(n for n in r['nodes'] if n['node_id']=='A')
    expected_mm = 10*3**3/(3*200_000_000*0.0001)*1000
    assert top['ux_mm'] == pytest.approx(expected_mm, rel=1e-8)
    assert base['reaction_Fx_kN'] == pytest.approx(-10, abs=1e-8)
    assert base['reaction_Mz_kNm'] == pytest.approx(30, abs=1e-8)


def test_unrestrained_frame_is_rejected_as_singular():
    nodes = [{'id':'A','x_m':0,'y_m':0},{'id':'B','x_m':1,'y_m':0}]
    members = [{'id':'B1','i':'A','j':'B','E_kN_m2':25e6,'A_m2':0.1,'I_m4':0.001}]
    with pytest.raises(ValueError, match='restrained'):
        analyse_frame_2d(nodes,members,{}, {'B':[1,0,0]})


def test_generated_frame_can_be_analysed():
    model=build_regular_frame(1,1,4,3,225,450,300,300,25)
    loads={'N1_0':[10,-20,0], 'N1_1':[10,-20,0]}
    r=analyse_frame_2d(model['nodes'],model['members'],model['supports'],loads)
    assert len(r['members']) == 3  # one roof beam and two columns
    assert all(math.isfinite(x['ux_mm']) and math.isfinite(x['uy_mm']) for x in r['nodes'])


def test_frame_rejects_mechanism_with_insufficient_rotational_restraint():
    nodes = [{'id':'A','x_m':0,'y_m':0},{'id':'B','x_m':4,'y_m':0}]
    members = [{'id':'B1','i':'A','j':'B','E_kN_m2':25_000_000,'A_m2':0.01,'I_m4':0.0001}]
    # Pin at A with no second restraint: rigid-body rotation mechanism remains.
    with pytest.raises(ValueError, match='unstable|ill-conditioned'):
        analyse_frame_2d(nodes, members, {'A':[True,True,False]}, {'B':[0,-10,0]})


def test_frame_stability_diagnostic_is_returned_for_stable_model():
    model = build_regular_frame(1, 1, 4, 3, 225, 450, 300, 300, 25)
    result = analyse_frame_2d(model['nodes'], model['members'], model['supports'], {'N1_0':[10,-20,0]})
    assert result['stability_check']['status'] == 'PASS'
    assert result['stability_check']['relative_stability_indicator'] > 1e-10


def test_frame_uniform_member_load_produces_reactions_and_equilibrium():
    model=build_regular_frame(1,1,4,3,225,450,300,300,25)
    beam=next(m for m in model["members"] if m["type"]=="Beam")
    result=analyse_frame_2d(model["nodes"],model["members"],model["supports"],{}, {beam["id"]:-10.0})
    assert result["global_equilibrium_check"]["sum_Fy_residual_kN"] == pytest.approx(0.0,abs=1e-6)
    assert result["global_equilibrium_check"]["sum_Mz_residual_kNm"] == pytest.approx(0.0,abs=1e-6)
    member=next(m for m in result["members"] if m["member_id"]==beam["id"])
    assert member["uniform_local_transverse_load_kN_m"] == -10.0


def test_one_storey_frame_has_roof_beam_label_b1_and_no_ground_beam():
    model=build_regular_frame(1,1,4,3,225,450,300,300,25)
    beams=[m for m in model["members"] if m["type"]=="Beam"]
    assert len(beams)==1 and beams[0]["id"]=="B1_1"
    assert beams[0]["i"]=="N1_0" and beams[0]["j"]=="N1_1"
