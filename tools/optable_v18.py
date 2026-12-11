"""Baseline v1.8 operating points: HP-127 x4 (2S x 2), MISC 28 W.
Coil modelled with air-side capacity limit (REVIEW_008 H-1):
  UA_eff = m_cp_air * (1 - exp(-UA_phys / m_cp_air)),  Q = UA_eff * (T_air_in - T_g_mean)
Run safe under `python3 -I` (loads siblings by path)."""
import importlib.util, os, math
_here = os.path.dirname(os.path.abspath(__file__))
def _load(n):
    s = importlib.util.spec_from_file_location(n, os.path.join(_here, n + ".py"))
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
pt = _load("parts_tec")
S, R, K = pt.params(*pt.CANDIDATES["TE Tech HP-127-1.4-1.5-74"][:4])
LED, MISC, CONV = 17.0, 28.0, 1.08

def ua_eff(UA_phys, airflow_m3h):
    mcp = airflow_m3h / 3600 * 1.2 * 1005
    return mcp * (1 - math.exp(-UA_phys / mcp))

if __name__ == "__main__":
    pts = [(30,13,14.0),(35,13,14.0),(38,13,15.0),(40,15,16.0)]
    for label, UAp, q in [("design 25/110", 25, 110), ("low 20/110", 20, 110), ("fan low 25/80", 25, 80)]:
        ue = ua_eff(UAp, q)
        print(f"--- UA_phys {UAp} W/K, airflow {q} m3/h -> UA_eff {ue:.1f} W/K")
        for Ta, Tw, Tair in pts:
            r = pt.solve(4, S, R, K, Ta, Tw, Tair, UAc=ue, Imax=6.3)
            print(f"  {Ta} C: P_TEC={r['P']:.0f} W I={r['I']:.2f} A V={r['Vstr']:.1f} V TOTAL={(r['P']+LED+MISC)*CONV:.0f} W" if r["ok"] else f"  {Ta}: FAIL {r['why']}")
    r = pt.solve(2, S, R, K, 40, 15, 16.0, UAc=ua_eff(25,110), led_light=0.0, Imax=6.3)
    print("single string 40 C LED off:", f"P={r['P']:.0f} W I={r['I']:.2f} A V={r['Vstr']:.1f} V" if r["ok"] else r["why"])
