"""Baseline v2.0 thermal check (REVIEW_010 I-1, I-2).
COTS Cu 40x80 blocks, 6 mm round channel. cold blocks in PARALLEL (each branch has NC isolation valve),
hot blocks in SERIES at 1.5 L/min. Channel convection per block from check9 correlations,
turbulator (wire coil) assumed to double h in laminar flow. Hot side: radiator+loop 0.06 K/W + block share.
Failed string is isolated (cold branch valve closed) -> residual leak ~1.5 W."""
import importlib.util, os, math, io, contextlib
_h = os.path.dirname(os.path.abspath(__file__))
def L(n):
    s = importlib.util.spec_from_file_location(n, os.path.join(_h, n + ".py"))
    m = importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()): s.loader.exec_module(m)
    return m
pt = L("parts_tec"); t4 = pt.t4; o = L("optable_v18")
S, R, K = pt.params(*pt.CANDIDATES["TE Tech HP-127-1.4-1.5-74"][:4])
UE = o.ua_eff(25, 110); VMAX = 26.0          # LM5176 28 V max, keep 2 V margin
R_HX = 0.06                                  # pancake coil, h_o ~240 natural + jet (REVIEW_010 I-3)
def blk(q_lpm, nu, k, Pr, turb, L_=0.30, D=0.006):
    v = q_lpm/60000/(math.pi*D*D/4); Re = v*D/nu
    if Re < 2300:
        Nu = max(4.36, 1.86*(Re*Pr*D/L_)**(1/3)) * (2.0 if turb else 1.0)
    else:
        f = (0.79*math.log(Re)-1.64)**-2; Nu = (f/8)*(Re-1000)*Pr/(1+12.7*math.sqrt(f/8)*(Pr**(2/3)-1))
    return 1/(Nu*k/D*math.pi*D*L_) + 0.01      # + spreading/brazed wall
cold = lambda q, turb: blk(q, 3.5e-6, 0.45, 31, turb)
hot = lambda q: blk(q, 1.3e-6, 0.47, 10, False)
def run(N, Ta, Tw, Tair, Rblk, Rh, led, leak=0.0):
    qa, qw, _ = t4.split_loads(Ta, T_air=Tair, RH=0.88, led_light=led); qa += 1.6
    Q = qa + qw + leak; Tg = min(Tair - qa/UE, Tw - qw*R_HX); Tb = Tg - Rblk*Q
    for i in range(20, 631):
        I = i/100; Th = Ta + 283.15
        for _ in range(150):
            Tc = Tb + 273.15 - 0.03*Q*(4/N); dT = Th - Tc
            qc = N*(S*I*Tc - 0.5*I*I*R - K*dT); P = N*(I*I*R + S*I*dT)
            Th = 0.5*Th + 0.5*(Ta + 273.15 + Rh*(qc + P))
        V = 2*(I*R + S*(Th - Tc))
        if V > VMAX: return None
        if qc >= Q: return P, I, V
    return None
if __name__ == "__main__":
    Rh2 = 0.06 + hot(1.5)/2; Rh1 = 0.06 + hot(1.5)
    print(f"hot block series 1.5 L/min: R/block {hot(1.5):.3f} -> Rh(2 str) {Rh2:.3f}, Rh(1 str) {Rh1:.3f}")
    for turb in (False, True):
        c2 = cold(0.5, turb)/2; c1 = cold(1.0, turb)
        print(f"\n== cold blocks parallel, turbulator={turb}: R_blk(2 str, 0.5 L/min each) {c2:.3f}, R_blk(1 str, 1.0 L/min) {c1:.3f}")
        for Ta, Tw, Tair in [(30,13,14.0),(35,13,14.0),(38,13,15.0),(40,15,16.0)]:
            r = run(4, Ta, Tw, Tair, c2, Rh2, 7.5)
            print(f"  normal {Ta} C: " + (f"P_TEC {r[0]:.0f} W, {r[1]:.2f} A, {r[2]:.1f} V, TOTAL {(r[0]+45)*1.08:.0f} W" if r else "not reachable"))
        for Ta in (35, 38, 40):
            for Tw, Tair in [(15,16.0),(16,17.0),(16,18.0)]:
                r = run(2, Ta, Tw, Tair, c1, Rh1, 0.0, leak=1.5)
                if r:
                    print(f"  fallback {Ta} C (1 string, LED off, isolated): water {Tw} / air {Tair:.0f} C -> P {r[0]:.0f} W, {r[1]:.2f} A, {r[2]:.1f} V, TOTAL {(r[0]+28)*1.08:.0f} W"); break
            else:
                print(f"  fallback {Ta} C: not reachable even at water 16 / air 18 C")
