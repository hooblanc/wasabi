"""TEC candidate comparison with datasheet maxima (baseline v1.4 policy points).
Module parameters are derived from Vmax, Imax, dTmax at the stated hot-side reference
temperature (standard Melcor/TE relations). Loads from thermal_v4.split_loads (UA_coil 20,
RH 0.88, coil fans +1.6 W). Cold side: block = min(glycol need, nutrient need), TIM 0.03 K/W.
Hot side Rh 0.08 K/W. String = 2 modules in series; string voltage limit 22.8 V.
"""
import importlib.util, os
_here = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("t4", os.path.join(_here, "thermal_v4.py"))
t4 = importlib.util.module_from_spec(_s); _s.loader.exec_module(t4)

# name: (Vmax, Imax, dTmax, Th_ref_C, source)
CANDIDATES = {
    "TEC1-12706 (generic)":        (16.3, 5.9, 75, 50, "Conrad/TRU datasheet, Th 50 C"),
    "Laird PT6-12-F2-4040":        (16.4, 6.0, 75, 50, "Laird datasheet, Th 50 C"),
    "Laird CP14,127,045 (8.5 A)":  (16.4, 8.5, 75, 50, "Laird datasheet, Th 50 C"),
    "TE Tech HP-127-1.4-1.5-74":   (16.7, 6.3, 74, 27, "TE Technology HP series, Th 300 K"),
    "TE Tech HP-199-1.4-1.15":     (24.6, 7.9, 69, 27, "TE Technology HP series, Th 300 K"),
}
VLIM = 22.8

def params(Vmax, Imax, dTmax, Th_C):
    Th = Th_C + 273.15
    S = Vmax/Th
    R = (Th-dTmax)*Vmax/(Imax*Th)
    K = (Th-dTmax)*Vmax*Imax/(2*Th*dTmax)
    return S, R, K

def solve(N, S, R, K, Ta, Tw, Tair, UAc=20.0, led_light=7.5, Rh=0.08, Imax=8.0):
    qa, qw, _ = t4.split_loads(Ta, T_air=Tair, RH=0.88, led_light=led_light)
    qa += 1.6
    Tg = Tair - qa/UAc
    Tblock = min(Tg - 0.05*qa, Tw - 0.10*qw)
    Q = qa + qw
    for i in range(20, int(Imax*100)+1):
        I = i/100
        Th = Ta + 273.15 + 10
        for _ in range(150):
            Tc = Tblock + 273.15 - 0.03*Q*(4/N)
            dT = Th - Tc
            qc = N*(S*I*Tc - 0.5*I*I*R - K*dT); P = N*(I*I*R + S*I*dT)
            Th = 0.5*Th + 0.5*(Ta + 273.15 + Rh*(qc+P))
        Vmod = I*R + S*(Th-Tc)
        if 2*Vmod > VLIM:
            return dict(ok=False, why=f"V limit ({2*Vmod:.1f} V)", Q=Q)
        if qc >= Q:
            return dict(ok=True, I=I, P=P, Vstr=2*Vmod, Th=Th-273.15, Q=Q, COP=qc/P)
    return dict(ok=False, why="capacity", Q=Q)

if __name__ == "__main__":
    MISC, CONV = 20.0, 1.08
    print(f"{'candidate':30s} | 38C Tw13/Tair15 (4 mod) | 40C Tw15/Tair16 (4 mod) | 40C single string, LED off")
    for name, (Vm, Im, dT, Thr, src) in CANDIDATES.items():
        S, R, K = params(Vm, Im, dT, Thr)
        out = []
        for Ta, Tw, Ta_air in [(38, 13, 15.0), (40, 15, 16.0)]:
            r = solve(4, S, R, K, Ta, Tw, Ta_air, Imax=Im)
            out.append(f"P={r['P']:.0f}W tot={(r['P']+17+MISC)*CONV:.0f}W I={r['I']:.2f} V={r['Vstr']:.1f}"
                       if r["ok"] else f"FAIL {r['why']}")
        r = solve(2, S, R, K, 40, 15, 16.0, led_light=0.0, Imax=Im)
        out.append(f"P={r['P']:.0f}W I={r['I']:.2f} V={r['Vstr']:.1f}" if r["ok"] else f"FAIL {r['why']}")
        print(f"{name:30s} | {out[0]:36s} | {out[1]:36s} | {out[2]}")
        print(f"{'':30s}   (S={S:.4f} V/K, R={R:.2f} ohm, K={K:.3f} W/K; {src})")
