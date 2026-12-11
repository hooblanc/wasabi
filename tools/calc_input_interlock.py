"""Detail design calc 01: input protection (LM74700 + LM5069) and interlock thresholds.
Datasheet constants as fetched 2026-12-11 (verify against final datasheet revision)."""
import math
print("== LM5069 main hot-swap ==")
VCL_min, VCL_typ, VCL_max = 48.5e-3, 55e-3, 61.5e-3; VCB = (80e-3,105e-3,130e-3)
RS = 5e-3
print(f"RS {RS*1e3:.0f} mOhm: I_LIM {VCL_min/RS:.1f}/{VCL_typ/RS:.1f}/{VCL_max/RS:.1f} A, CB {VCB[0]/RS:.0f}/{VCB[1]/RS:.0f}/{VCB[2]/RS:.0f} A")
Vin=24; P_min_allowed = Vin*5e-3/RS
P_LIM=30.0; C_bus=1000e-6
t_start = C_bus*Vin**2/(2*P_LIM)
print(f"P_LIM floor (VSNS>=5mV) {P_min_allowed:.0f} W -> choose {P_LIM:.0f} W; inrush C {C_bus*1e6:.0f} uF -> t_start ~ {t_start*1e3:.1f} ms")
for C_T in (330e-9, 470e-9):
    tmin = C_T*3.76/120e-6; ttyp = C_T*4.0/85e-6; tmax = C_T*4.16/51e-6
    print(f"C_TIMER {C_T*1e9:.0f} nF: t_flt min/typ/max {tmin*1e3:.1f}/{ttyp*1e3:.1f}/{tmax*1e3:.1f} ms")
# UVLO / OVLO dividers
Ihys=21e-6; Vth=2.5
Vfall, Vrise = 18.0, 20.0
R1 = (Vrise-Vfall)/Ihys; R2 = R1/(Vfall/Vth-1)
print(f"UVLO: R1 {R1/1e3:.1f}k, R2 {R2/1e3:.2f}k  (fall {Vfall} V / rise {Vrise} V)")
Vovr, Vovf = 30.0, 28.0
R3 = (Vovr-Vovf)/Ihys; R4 = R3/(Vovr/Vth-1)
print(f"OVLO: R3 {R3/1e3:.1f}k, R4 {R4/1e3:.2f}k  (rise {Vovr} V / fall {Vovf} V)")
# per-module load switch
RSm = 6e-3
print(f"module LM5069-1 RS {RSm*1e3:.0f} mOhm: I_LIM {VCL_min/RSm:.1f}/{VCL_typ/RSm:.1f}/{VCL_max/RSm:.1f} A (fallback module input 5.5 A)")
print("\n== LM74700 MOSFET RDS(on) window ==")
for I in (7.0, 8.0):
    print(f"I {I} A: {20e-3/I*1e3:.1f} .. {50e-3/I*1e3:.1f} mOhm (VGS 4.5 V), VDS >= 75 V")
print("\n== TEC driver average current limit (LM5175 ISNS, 43/50/57 mV) ==")
for R in (8e-3, 8.5e-3):
    print(f"R_SNS {R*1e3} mOhm: {43e-3/R:.2f}/{50e-3/R:.2f}/{57e-3/R:.2f} A  (fallback need 4.90 A, TEC Imax 6.3 A)")
print("\n== NTC window comparators (10k, B=3950, Vref 2.5 V ratiometric) ==")
B,R25=3950,10e3
Rn=lambda T: R25*math.exp(B*(1/(T+273.15)-1/298.15))
def node(T,Rp): return 2.5*Rn(T)/(Rn(T)+Rp)
for name,Rp,trip,plaus in [("hot side over-temp",Rn(65),65,(-30,None)),("glycol freeze",Rn(2),2,(None,95))]:
    print(f"{name}: R_pullup {Rp/1e3:.2f}k, V(trip {trip} C) {node(trip,Rp):.3f} V, slope {(node(trip+1,Rp)-node(trip-1,Rp))/2*1e3:.1f} mV/K")
    lo,hi=plaus
    if lo is not None: print(f"   open-detect band edge V({lo} C) {node(lo,Rp):.3f} V  (NTC open -> 2.5 V)")
    if hi is not None: print(f"   short-detect band edge V({hi} C) {node(hi,Rp):.3f} V  (NTC short -> 0 V)")
print("\n== Missing-pulse (hot loop flow) ==")
for k in (11.0, 23.0):  # pulses per litre/min-equivalent Hz per L/min (sensor dependent)
    f_trip = k*1.0; tau = 1/f_trip
    print(f"sensor {k:.0f} Hz per L/min: f(1.5 L/min) {k*1.5:.1f} Hz, trip below 1.0 L/min -> tau {tau*1e3:.0f} ms (+/-20% RC), detection <= {2*tau*1e3:.0f} ms")
