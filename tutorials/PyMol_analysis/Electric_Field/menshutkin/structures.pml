load menshutkin_RC.xyz, RC
load menshutkin_TS.xyz, TS
load menshutkin_PC.xyz, PC
bns RC, grey85
bns TS, grey85
bns PC, grey85
unbond TS and index 1, TS and index 2
unbond TS and index 2, TS and index 3
unbond PC and index 2, PC and index 3
unbond RC and index 1, RC and index 2
distance ts_nc, TS and index 1, TS and index 2
distance ts_ccl, TS and index 2, TS and index 3
hide labels
set dash_color, grey40
set dash_radius, 0.06
set dash_gap, 0.25
set_view (1,0,0, 0,1,0, 0,0,1, 0,0,-30, 0,0,0, 26,34,-20)
turn x, -20
turn y, 15
disable all
enable RC
ray 900, 600
png RC.png, dpi=300
disable all
enable TS
enable ts_nc
enable ts_ccl
ray 900, 600
png TS.png, dpi=300
disable all
enable PC
ray 900, 600
png PC.png, dpi=300
