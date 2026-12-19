# Standalone OpenSees 3.8.0 verification for Atlas BM005 and BM006.
# Units: kN, m, kN/m^2, m^2, m^4. 2D frame, 3 DOF/node.
# Output CSV includes nodal translations/rotations, support reactions and
# element localForce vectors. Confirm element local-force sign/order against
# the Atlas [Ni, Vi, Mi, Nj, Vj, Mj] convention before marking those rows PASS.

set out [open "opensees_bm005_bm006_results.csv" "w"]
puts $out "case,type,id,ux_m,uy_m,rz_rad,rx_kN,ry_kN,rm_kNm,Ni_kN,Vi_kN,Mi_kNm,Nj_kN,Vj_kN,Mj_kNm"

proc run_case {out case_id load_node fx fy mz} {
    wipe
    model BasicBuilder -ndm 2 -ndf 3
    set E 200000000.0
    set A 0.020
    set I 0.000080
    node 1 0.0 0.0
    node 2 6.0 0.0
    node 3 0.0 3.0
    node 4 3.0 3.0
    node 5 6.0 3.0
    fix 1 1 1 1
    fix 2 1 1 1
    geomTransf Linear 1
    element elasticBeamColumn 1 1 3 $A $E $I 1
    element elasticBeamColumn 2 2 5 $A $E $I 1
    element elasticBeamColumn 3 3 4 $A $E $I 1
    element elasticBeamColumn 4 4 5 $A $E $I 1
    timeSeries Linear 1
    pattern Plain 1 1 {
        load $load_node $fx $fy $mz
    }
    constraints Plain
    numberer RCM
    system BandGeneral
    test NormDispIncr 1.0e-12 20
    algorithm Linear
    integrator LoadControl 1.0
    analysis Static
    set ok [analyze 1]
    if {$ok != 0} {
        puts $out "$case_id,ERROR,analysis_failed,,,,,,,,,,,,"
        flush $out
        return
    }
    reactions
    foreach n {1 2 3 4 5} {
        set d [nodeDisp $n]
        set r [nodeReaction $n]
        puts $out "$case_id,NODE,$n,[lindex $d 0],[lindex $d 1],[lindex $d 2],[lindex $r 0],[lindex $r 1],[lindex $r 2],,,,,,"
    }
    foreach e {1 2 3 4} {
        set v [eleResponse $e localForce]
        puts $out "$case_id,ELEMENT,$e,,,,,,,[lindex $v 0],[lindex $v 1],[lindex $v 2],[lindex $v 3],[lindex $v 4],[lindex $v 5]"
    }
    flush $out
}

# BM005: 20 kN downward at top-middle node (TM = node 4).
run_case $out BM005 4 0.0 -20.0 0.0
# BM006: 20 kN rightward at top-left node (TL = node 3).
run_case $out BM006 3 20.0 0.0 0.0
close $out
puts "Completed BM005 and BM006. Results written to opensees_bm005_bm006_results.csv"
