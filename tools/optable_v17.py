"""Baseline v1.7 operating-point table: TE Tech HP-127-1.4-1.5-74 x4 (2S x 2), MISC 28 W (REVIEW_007 A)."""
import parts_tec as pt
S,R,K = pt.params(*pt.CANDIDATES["TE Tech HP-127-1.4-1.5-74"][:4])
LED, MISC, CONV = 17.0, 28.0, 1.08
for Ta,Tw,Tair in [(30,13,14.0),(35,13,14.0),(38,13,15.0),(40,15,16.0)]:
    r = pt.solve(4,S,R,K,Ta,Tw,Tair,Imax=6.3)
    print(Ta,Tw,Tair, f"Q={r['Q']:.0f}W P_TEC={r['P']:.0f}W I={r['I']:.2f}A Vstr={r['Vstr']:.1f}V TOTAL={(r['P']+LED+MISC)*CONV:.0f}W COP={r['COP']:.2f}")
