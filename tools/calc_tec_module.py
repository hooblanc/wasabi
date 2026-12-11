"""Detail design calc 02: LM5175 TEC driver module (one string, 2S HP-127).
Datasheet constants per 2026-12-11 fetch (equations partly reconstructed -> verify with TI quickstart)."""
import math
f=200e3; eta=0.95
Vin_min, Vin_nom, Vin_max = 18.0, 24.0, 30.0    # LM5069 UVLO 18 V / OVLO 30 V
R_str = 2*2.0                                    # 2S HP-127, R_module ~2.0 ohm (parts_tec params)
pts = {"normal 40C":(16.9,2.96),"fallback 40C":(25.6,4.90),"design max":(28.0,5.0),"low":(5.0,0.8)}
L=15e-6; Rcs=10e-3; Risns=8e-3; DCR=15e-3; Rds=8e-3; Cout_eff=220e-6; ESR=10e-3
print("== Inductor sizing ==")
Lb = 14*(28-14)/(0.4*5*f*28); Lbo = Vin_min**2*(28-Vin_min)/(0.4*5*f*28**2)
print(f"buck-worst (28->14 V, 0.4*5 A ripple): {Lb*1e6:.1f} uH, boost-worst (18->28 V): {Lbo*1e6:.1f} uH -> choose {L*1e6:.0f} uH")
print("== Operating points ==")
for name,(Vo,Io) in pts.items():
    for Vi in (Vin_min, Vin_nom):
        if Vo < Vi:   # buck
            D=Vo/Vi; IL=Io; dI=Vo*(1-D)/(L*f); mode="buck"
        else:
            D=1-Vi/Vo; IL=Io*Vo/(Vi*eta); dI=Vi*D/(L*f); mode="boost"
        pk=IL+dI/2; ton=(D if mode=="buck" else 1)/f
        Pcond = IL**2*(Rds*(1 if mode=="boost" else D)+ (Rds*D+Rds*(1-D) if mode=="boost" else Rds*(1-D))) + IL**2*DCR + Io**2*Risns
        print(f"{name:12s} Vin {Vi:4.0f}: {mode:5s} D {D:.3f}  IL {IL:4.2f} A  dI {dI:4.2f} A  Ipk {pk:4.2f} A  P_cond~{Pcond:4.2f} W")
D=1/Vin_nom; print(f"min on-time at 24->1 V: D {D:.3f} -> t_on {D/f*1e9:.0f} ns (DCM/pulse-skip below)")
print("== Current sense (CS, low-side) ==")
for R in (8e-3, 10e-3):
    print(f"R_CS {R*1e3:.0f} mOhm: buck valley limit {53.2e-3/R:.1f}/{76e-3/R:.1f}/{98e-3/R:.1f} A, boost peak limit {119e-3/R:.1f}/{170e-3/R:.1f}/{221e-3/R:.1f} A")
print(f"ISNS {Risns*1e3:.0f} mOhm: {43e-3/Risns:.2f}/{50e-3/Risns:.2f}/{57e-3/Risns:.2f} A")
print("== Output ripple (TEC current ripple) ==")
for name,(Vo,Io) in pts.items():
    Vi=Vin_nom
    if Vo<Vi:
        D=Vo/Vi; dI=Vo*(1-D)/(L*f); dV=dI/(8*f*Cout_eff)+ESR*dI
    else:
        D=1-Vi/Vo; IL=Io*Vo/(Vi*eta); dI=Vi*D/(L*f); dV=Io*D/(f*Cout_eff)+ESR*(IL+dI/2)
    print(f"{name:12s}: dV {dV*1e3:5.1f} mVpp -> TEC ripple {dV/R_str*1e3:5.1f} mA = {dV/R_str/max(Io,0.1)*100:4.2f} % of {Io} A")
print("== FB network (min output 2.0 V, current-sink setpoint) ==")
Rt=100e3; Rb=66.5e3; Vmin=0.8*(1+Rt/Rb); Imax=(28.3-Vmin)/Rt; Re=0.33/Imax
print(f"Rt {Rt/1e3:.0f}k Rb {Rb/1e3:.1f}k -> Vmin {Vmin:.3f} V; sink {Imax*1e6:.0f} uA at DAC FS -> Re {Re:.0f} ohm (use 1.24k); LSB {(28.3-Vmin)/4096*1e3:.1f} mV")
Gfb=Rb/(Rt+Rb)
print("== Compensation (peak current mode, gm 1.27 mS, A_CS 5) ==")
gm=1.27e-3; Gcs=1/(5*Rcs); fc=4e3
Rc=2*math.pi*fc*Cout_eff/(Gfb*gm*Gcs); fp=1/(2*math.pi*R_str*Cout_eff); Cc=1/(2*math.pi*Rc*fp); Cc2=1/(2*math.pi*Rc*100e3)
print(f"FB small-signal ratio {Gfb:.2f}; Gcs {Gcs:.0f} A/V; fc {fc/1e3:.0f} kHz -> Rc {Rc:.0f} ohm, load pole {fp:.0f} Hz -> Cc {Cc*1e6:.2f} uF, Cc2 {Cc2*1e9:.2f} nF")
for Vi in (Vin_min, Vin_nom):
    Vo,Io=28.0,5.0; D=1-Vi/Vo; R=Vo/Io; frhp=R*(1-D)**2/(2*math.pi*L)
    print(f"RHP zero Vin {Vi:.0f} -> 28 V/5 A: {frhp/1e3:.1f} kHz (fc <= {frhp/3e3:.1f} kHz)")
print("== Soft-start ==")
Css=68e-9; print(f"C_SS {Css*1e9:.0f} nF -> {Css*0.8/5e-6*1e3:.1f} ms")
print("== INA240A1 (20 V/V) on 8 mOhm, REF 1.65 V ==")
g=20*Risns
for I in (-0.2, 5.0, 6.0, 7.1): print(f"I {I:5.1f} A -> {1.65+g*I:.3f} V")
