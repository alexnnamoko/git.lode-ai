"""Linear-elastic 2D Euler-Bernoulli frame analysis by the direct stiffness method.

Research implementation: prismatic members, small displacements, first-order elastic
analysis, rigid joints, no releases, uniform transverse member loads only, and no second-order effects.
"""
from __future__ import annotations
import math
import numpy as np


def analyse_frame_2d(nodes, members, supports, nodal_loads, member_loads=None):
    """Solve a 2D frame. Units: m, kN, kN/m² (E), m² (A), m⁴ (I).

    Node dict: {id, x_m, y_m}; member: {id, i, j, E_kN_m2, A_m2, I_m4};
    supports: {node_id: [ux_fixed, uy_fixed, rz_fixed]};
    nodal_loads: {node_id: [Fx_kN, Fy_kN, Mz_kNm]}.
    """
    if len(nodes) < 2 or not members:
        raise ValueError("The model needs at least two nodes and one member.")
    ids = [n["id"] for n in nodes]
    if len(set(ids)) != len(ids):
        raise ValueError("Node identifiers must be unique.")
    index = {nid: i for i, nid in enumerate(ids)}
    ndof = 3 * len(nodes)
    K = [[0.0] * ndof for _ in range(ndof)]
    F = [0.0] * ndof
    element_data = []
    member_loads = member_loads or {}

    for m in members:
        if m["i"] not in index or m["j"] not in index:
            raise ValueError(f"Member {m.get('id')} refers to an unknown node.")
        ni, nj = nodes[index[m["i"]]], nodes[index[m["j"]]]
        dx, dy = nj["x_m"] - ni["x_m"], nj["y_m"] - ni["y_m"]
        L = math.hypot(dx, dy)
        E, A, I = m["E_kN_m2"], m["A_m2"], m["I_m4"]
        if L <= 1e-9 or min(E, A, I) <= 0:
            raise ValueError(f"Member {m.get('id')} has invalid length or section/material properties.")
        c, s = dx / L, dy / L
        EA_L, EI = E * A / L, E * I
        k = [[0.0]*6 for _ in range(6)]
        vals = [
            [ EA_L,0,0,-EA_L,0,0],
            [0,12*EI/L**3,6*EI/L**2,0,-12*EI/L**3,6*EI/L**2],
            [0,6*EI/L**2,4*EI/L,0,-6*EI/L**2,2*EI/L],
            [-EA_L,0,0,EA_L,0,0],
            [0,-12*EI/L**3,-6*EI/L**2,0,12*EI/L**3,-6*EI/L**2],
            [0,6*EI/L**2,2*EI/L,0,-6*EI/L**2,4*EI/L],
        ]
        k = vals
        # d_local = T d_global; each node block rotates translations only.
        T = [[0.0]*6 for _ in range(6)]
        for off in (0,3):
            T[off][off]=c; T[off][off+1]=s
            T[off+1][off]=-s; T[off+1][off+1]=c
            T[off+2][off+2]=1.0
        kg = [[sum(T[p][a]*k[p][q]*T[q][b] for p in range(6) for q in range(6)) for b in range(6)] for a in range(6)]
        dofs = [3*index[m["i"]],3*index[m["i"]]+1,3*index[m["i"]]+2,3*index[m["j"]],3*index[m["j"]]+1,3*index[m["j"]]+2]
        for a in range(6):
            for b in range(6): K[dofs[a]][dofs[b]] += kg[a][b]
        # Consistent nodal load vector for a uniform transverse load in local
        # +y direction. Convert to global coordinates with T^T and assemble.
        q_local=float(member_loads.get(m["id"], 0.0))
        if not math.isfinite(q_local):
            raise ValueError(f"Member load for {m.get('id')} must be finite.")
        f_local=[0.0,q_local*L/2.0,q_local*L**2/12.0,0.0,q_local*L/2.0,-q_local*L**2/12.0]
        f_global=[sum(T[a][b]*f_local[a] for a in range(6)) for b in range(6)]
        for a in range(6): F[dofs[a]] += f_global[a]
        element_data.append((m, dofs, T, k, L, c, s, f_local, q_local))

    for nid, load in nodal_loads.items():
        if nid not in index or len(load) != 3:
            raise ValueError("Nodal loads must reference an existing node and contain Fx, Fy and Mz.")
        for j in range(3): F[3*index[nid]+j] += float(load[j])

    fixed = set()
    for nid, flags in supports.items():
        if nid not in index or len(flags) != 3:
            raise ValueError("Support definitions must reference an existing node and contain three restraint flags.")
        for j, flag in enumerate(flags):
            if flag: fixed.add(3*index[nid]+j)
    free = [i for i in range(ndof) if i not in fixed]
    if not fixed:
        raise ValueError("At least one restrained degree of freedom is required.")
    if not free:
        raise ValueError("The model has no free degrees of freedom.")
    # Normalize the free stiffness matrix by its diagonal before checking and
    # solving. This removes the mixed translation/rotation units from the
    # numerical stability test and makes near-mechanisms easier to detect.
    Kred = np.asarray([[K[i][j] for j in free] for i in free], dtype=float)
    Fred = np.asarray([F[i] for i in free], dtype=float)
    diagonal = np.diag(Kred)
    if not np.all(np.isfinite(Kred)) or np.any(diagonal <= 0.0):
        raise ValueError("The frame is unstable: one or more free degrees of freedom have no positive stiffness. Check supports and connectivity.")
    scale = np.sqrt(diagonal)
    Kscaled = Kred / np.outer(scale, scale)
    eigenvalues = np.linalg.eigvalsh((Kscaled + Kscaled.T) * 0.5)
    largest = float(np.max(np.abs(eigenvalues)))
    smallest = float(np.min(eigenvalues))
    if largest == 0.0 or smallest <= largest*1e-10:
        raise ValueError("The frame is unstable or numerically ill-conditioned (a sway/rotation mechanism or inadequate restraint was detected). Check supports, connectivity and member properties.")

    # Gaussian elimination with partial pivoting on the normalized system.
    Ared = Kscaled.tolist()
    bred = (Fred/scale).tolist()
    n = len(free)
    for col in range(n):
        pivot = max(range(col,n), key=lambda r: abs(Ared[r][col]))
        if abs(Ared[pivot][col]) < 1e-12:
            raise ValueError("The frame is unstable or numerically ill-conditioned. Check supports, connectivity and member properties.")
        Ared[col], Ared[pivot] = Ared[pivot], Ared[col]
        bred[col], bred[pivot] = bred[pivot], bred[col]
        p = Ared[col][col]
        for j in range(col,n): Ared[col][j] /= p
        bred[col] /= p
        for r in range(n):
            if r == col: continue
            factor = Ared[r][col]
            if factor:
                for j in range(col,n): Ared[r][j] -= factor*Ared[col][j]
                bred[r] -= factor*bred[col]
    disp = [0.0]*ndof
    for i, dof in enumerate(free): disp[dof] = bred[i]/scale[i]
    reactions = [sum(K[i][j]*disp[j] for j in range(ndof))-F[i] for i in range(ndof)]
    member_results = []
    for m, dofs, T, kl, L, c, s, f_local, q_local in element_data:
        dg = [disp[d] for d in dofs]
        dl = [sum(T[a][b]*dg[b] for b in range(6)) for a in range(6)]
        end = [sum(kl[a][b]*dl[b] for b in range(6))-f_local[a] for a in range(6)]
        member_results.append({"member_id":m["id"],"length_m":L,"uniform_local_transverse_load_kN_m":q_local,"local_end_actions_kN_kNm":end})
    node_results = []
    for i,nod in enumerate(nodes):
        node_results.append({"node_id":nod["id"],"ux_mm":disp[3*i]*1000,"uy_mm":disp[3*i+1]*1000,"rotation_rad":disp[3*i+2],"reaction_Fx_kN":reactions[3*i],"reaction_Fy_kN":reactions[3*i+1],"reaction_Mz_kNm":reactions[3*i+2]})
    # Independent global equilibrium from support reactions and external load
    # resultants. Uniform local transverse member loads are represented by their
    # resultant at each member midpoint for global force/moment balance.
    reaction_fx=sum(item["reaction_Fx_kN"] for item in node_results)
    reaction_fy=sum(item["reaction_Fy_kN"] for item in node_results)
    reaction_mz=sum(item["reaction_Mz_kNm"] + item["reaction_Fy_kN"]*next(n["x_m"] for n in nodes if n["id"]==item["node_id"]) - item["reaction_Fx_kN"]*next(n["y_m"] for n in nodes if n["id"]==item["node_id"]) for item in node_results)
    applied_fx=sum(float(v[0]) for v in nodal_loads.values())
    applied_fy=sum(float(v[1]) for v in nodal_loads.values())
    applied_mz=sum(float(v[2]) + float(v[1])*next(n["x_m"] for n in nodes if n["id"]==nid) - float(v[0])*next(n["y_m"] for n in nodes if n["id"]==nid) for nid,v in nodal_loads.items())
    for m, dofs, T, kl, L, c, s, f_local, q_local in element_data:
        fx=q_local*L*(-s); fy=q_local*L*c
        ni=next(n for n in nodes if n["id"]==m["i"]); nj=next(n for n in nodes if n["id"]==m["j"])
        xm=(ni["x_m"]+nj["x_m"])/2; ym=(ni["y_m"]+nj["y_m"])/2
        applied_fx+=fx; applied_fy+=fy; applied_mz+=xm*fy-ym*fx
    equilibrium={"sum_Fx_residual_kN":reaction_fx+applied_fx,"sum_Fy_residual_kN":reaction_fy+applied_fy,"sum_Mz_residual_kNm":reaction_mz+applied_mz}
    if max(abs(v) for v in equilibrium.values())>1e-5:
        raise ArithmeticError(f"Global frame equilibrium check failed: {equilibrium}")
    return {"method":"2D linear-elastic direct stiffness method","nodes":node_results,"members":member_results,"member_loads_applied_kN_m":{str(k):float(v) for k,v in member_loads.items()},"global_equilibrium_check":equilibrium,"free_dof_count":len(free),"restrained_dof_count":len(fixed),"stability_check":{"status":"PASS","normalized_min_eigenvalue":smallest,"normalized_max_eigenvalue":largest,"relative_stability_indicator":smallest/largest},"limitations":["Planar 2D frame only.","Linear elastic, first-order, small-displacement analysis.","Prismatic Euler-Bernoulli members with rigid joints; no end releases.","Member loads are limited to uniform transverse loads in each member local axis; point loads, axial distributed loads and load patterns are not implemented.","No 3D effects, torsion, shear deformation, P-Delta, buckling, dynamic or foundation-soil analysis.","Results are analysis actions, not BS 8110 design or approval."]}
