v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N 220 -190 290 -190 {lab=#net1}
N 290 -290 290 -190 {lab=#net1}
N 220 -150 290 -150 {lab=#net1}
N 290 -190 290 -150 {lab=#net1}
N 220 -110 290 -110 {lab=#net1}
N 290 -150 290 -110 {lab=#net1}
N 220 -50 290 -50 {lab=#net1}
N 290 -110 290 -50 {lab=#net1}
N 220 -10 290 -10 {lab=#net1}
N 290 -50 290 -10 {lab=#net1}
N 220 150 290 150 {lab=#net1}
N 290 -10 290 150 {lab=#net1}
N 220 -170 340 -170 {lab=0}
N 340 -170 340 -90 {lab=0}
N 220 -90 340 -90 {lab=0}
N 220 -70 340 -70 {lab=0}
N 340 -90 340 -70 {lab=0}
N 340 -70 340 -30 {lab=0}
N 220 -30 340 -30 {lab=0}
N 220 30 340 30 {lab=0}
N 340 -30 340 30 {lab=0}
N 220 250 340 250 {lab=0}
N 340 30 340 250 {lab=0}
N 340 250 340 280 {lab=0}
N 220 -210 450 -210 {lab=op_0}
N 220 -130 450 -130 {lab=op_1}
N 220 10 450 10 {lab=op_3}
N 220 50 450 50 {lab=op_6}
N 220 70 450 70 {lab=op_4}
N 220 90 450 90 {lab=op_2}
N 220 110 450 110 {lab=op_10}
N 220 130 450 130 {lab=op_8}
N 220 170 450 170 {lab=op_7}
N 220 190 450 190 {lab=op_5}
N 220 210 450 210 {lab=op_11}
N 220 230 450 230 {lab=op_9}
N -240 -210 -80 -210 {lab=i_1}
N -240 -190 -80 -190 {lab=i_1}
N -240 -170 -80 -170 {lab=i_1}
N -240 -150 -80 -150 {lab=i_0}
N -240 -130 -80 -130 {lab=i_1}
N -240 -110 -80 -110 {lab=i_1}
N -240 -90 -80 -90 {lab=i_1}
N -240 -70 -80 -70 {lab=i_0}
N -240 -50 -80 -50 {lab=i_2}
N -240 -30 -80 -30 {lab=i_0}
N -240 -10 -80 -10 {lab=i_0}
N -240 10 -80 10 {lab=i_1}
N 290 -290 570 -290 {lab=#net1}
N 570 -290 570 -250 {lab=#net1}
N 340 280 570 280 {lab=0}
N 570 -190 570 280 {lab=0}
C {absolute_final.sym} 70 20 0 0 {name=x1}
C {gnd.sym} 340 280 0 0 {name=l1 lab=0}
C {lab_wire.sym} 450 -210 0 0 {name=p1 sig_type=std_logic lab=op_0}
C {lab_wire.sym} 450 -130 0 0 {name=p2 sig_type=std_logic lab=op_1}
C {lab_wire.sym} 450 10 0 0 {name=p3 sig_type=std_logic lab=op_3}
C {lab_wire.sym} 450 50 0 0 {name=p4 sig_type=std_logic lab=op_6
}
C {lab_wire.sym} 450 70 0 0 {name=p5 sig_type=std_logic lab=op_4}
C {lab_wire.sym} 450 90 0 0 {name=p6 sig_type=std_logic lab=op_2}
C {lab_wire.sym} 450 110 0 0 {name=p7 sig_type=std_logic lab=op_10
}
C {lab_wire.sym} 450 130 0 0 {name=p8 sig_type=std_logic lab=op_8
}
C {lab_wire.sym} 450 170 0 0 {name=p9 sig_type=std_logic lab=op_7}
C {lab_wire.sym} 450 190 0 0 {name=p10 sig_type=std_logic lab=op_5
}
C {lab_wire.sym} 450 210 0 0 {name=p11 sig_type=std_logic lab=op_11}
C {lab_wire.sym} 450 230 0 0 {name=p12 sig_type=std_logic lab=op_9}
C {lab_wire.sym} -240 -210 0 0 {name=p13 sig_type=std_logic lab=i_1}
C {lab_wire.sym} -240 -190 0 0 {name=p14 sig_type=std_logic lab=i_1}
C {lab_wire.sym} -240 -150 0 0 {name=p15 sig_type=std_logic lab=i_0}
C {lab_wire.sym} -240 -70 0 0 {name=p16 sig_type=std_logic lab=i_0}
C {lab_wire.sym} -240 -50 0 0 {name=p17 sig_type=std_logic lab=i_2}
C {lab_wire.sym} -240 -10 0 0 {name=p18 sig_type=std_logic lab=i_0}
C {lab_wire.sym} -240 -170 0 0 {name=p19 sig_type=std_logic lab=i_1}
C {lab_wire.sym} -240 -110 0 0 {name=p20 sig_type=std_logic lab=i_1}
C {lab_wire.sym} -240 -30 0 0 {name=p21 sig_type=std_logic lab=i_0}
C {lab_wire.sym} -240 10 0 0 {name=p22 sig_type=std_logic lab=i_1}
C {lab_wire.sym} -240 -90 0 0 {name=p23 sig_type=std_logic lab=i_1}
C {lab_wire.sym} -240 -130 0 0 {name=p24 sig_type=std_logic lab=i_1}
C {code_shown.sym} 810 -240 0 0 {name=sim only_toplevel=false value=".include absolute_final_extracted.spice
.control
tran 10p 20n
plot v(i_2) v(op_11)

meas tran op_rise TRIG v(i_2) VAL=0.9 RISE=1
+ TARG v(op_11) VAL=0.9 RISE=1

meas tran op_fall TRIG v(i_2) VAL=0.9 FALL=1
+ TARG v(op_11) VAL=0.9 FALL=1

let op_delay = (op_rise+op_fall)/2
print op_delay

.endc"}
C {sky130_fd_pr/corner.sym} 430 -470 0 0 {name=CORNER only_toplevel=false corner=tt}
C {vsource.sym} 570 -220 0 0 {name=V1 value=1.8 savecurrent=false}
C {vsource.sym} -110 430 0 0 {name=V2 value=0 savecurrent=false}
C {vsource.sym} -10 430 0 0 {name=V3 value=1.8 savecurrent=false}
C {vsource.sym} 90 430 0 0 {name=V4 value="PULSE(0 1.8 0 5p 5p 5n 10n)" savecurrent=false}
C {lab_wire.sym} -110 400 0 0 {name=p25 sig_type=std_logic lab=i_0}
C {lab_wire.sym} -10 400 0 0 {name=p26 sig_type=std_logic lab=i_1}
C {lab_wire.sym} 90 400 0 0 {name=p27 sig_type=std_logic lab=i_2}
C {gnd.sym} -110 460 0 0 {name=l2 lab=0}
C {gnd.sym} -10 460 0 0 {name=l3 lab=0}
C {gnd.sym} 90 460 0 0 {name=l4 lab=0}
C {vsource.sym} 310 430 0 0 {name=V5 value="PULSE(1.8 0 0 5p 5p 5n 10n)" savecurrent=false}
C {lab_wire.sym} 310 400 0 0 {name=p28 sig_type=std_logic lab=i_3}
C {gnd.sym} 310 460 0 0 {name=l5 lab=0}
