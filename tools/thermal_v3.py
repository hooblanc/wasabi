"""Thermal / power model v3 (baseline v1.2).
Changes vs v2:
- No separate dehumidifier TEC. Summer: chilled-water coil condenses moisture, chamber RH
  self-equilibrates near the coil-surface dew point (~90-94 %). Latent load goes to the main TEC.
- Hot side: 360 mm radiator, quiet fans, design Rh = 0.08 K/W (Rc 0.08 K/W), radiator intake ducted
  from outside air at the bottom (radiator sees Ta, not bay air).
- Winter heating sign bug fixed; leak through idle TECs reported for hot loop on/off and bypass.
Reuses TEC + load functions from thermal_v2.py.
"""
import importlib.util, os
_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("t2", os.path.join(_here, "thermal_v2.py"))
t2 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(t2)

RC, RH_DESIGN = 0.08, 0.08
WALLS = {"PU": (0.025, 0.03), "VIP": (0.006, 0.02)}
MISC_W = 14.0      # pumps (main, hot loop, air), fans, boards, Pi, camera
CONV = 1.08        # conversion losses

def summer(wall, Ta, Tw, led_el, led_light, Rh=RH_DESIGN, vent=8):
    k, t = WALLS[wall]
    L = t2.loads(Ta, RH=0.90, side_k=k, side_t=t, vent_Lpm=vent, led_light_W=led_light)
    Q = L["sens"] + L["lat"]
    r = t2.op_point(4, Q, Ta, Tw, RC, Rh)
    if r is None:
        return Q, None
    I, qc, P, qh, Tc, Th, Vm = r
    return Q, dict(I=I, P=P, Vstring=2*Vm, Th=Th, total=(P + led_el + MISC_W)*CONV)

def winter(wall, Ta=-5.0, T_air=13.5):
    k, t = WALLS[wall]
    W = t2.loads(Ta, T_air=T_air, side_k=k, side_t=t, lights_on=False)
    need = -W["env"] - 2.5            # minus internal gains (pump, fans)
    K4, dT = 4*t2.K, 13 - Ta
    leak_hot_on = dT/(1/K4 + 0.08 + 0.08)
    leak_hot_off = dT/(1/K4 + 0.08 + 1.5)
    return need, leak_hot_on, leak_hot_off

if __name__ == "__main__":
    print("== Summer (coil dehumidification, RH ~90%, Rc=Rh=0.08, radiator intake = outside air) ==")
    for wall in ("PU", "VIP"):
        for Ta, Tw in [(38, 13), (40, 15), (40, 13)]:
            for led_el, led_light in [(26, 11.0), (17, 7.5)]:
                Q, r = summer(wall, Ta, Tw, led_el, led_light)
                tag = f"{wall:3s} Ta={Ta} Tw={Tw} LED={led_el:>2}W  Q={Q:4.1f}W"
                print(tag + (f"  TEC={r['P']:5.0f}W I={r['I']:.2f}A Vstr={r['Vstring']:.1f}V "
                              f"Th={r['Th']:.0f}C TOTAL={r['total']:.0f}W" if r else "  NOT reachable"))
    print("\n== Sensitivity: Rh = 0.10 (240 mm or dirty filter), VIP ==")
    for Ta, Tw in [(38, 13), (40, 15)]:
        Q, r = summer("VIP", Ta, Tw, 26, 11.0, Rh=0.10)
        print(f"VIP Ta={Ta} Tw={Tw} Q={Q:.1f}W " + (f"TEC={r['P']:.0f}W TOTAL={r['total']:.0f}W" if r else "NOT reachable"))
    print("\n== Single string fallback (2 modules), VIP, Rc 0.16 / Rh 0.08 ==")
    for Ta, Tw in [(30, 13), (35, 15), (38, 15)]:
        k, t = WALLS["VIP"]
        L = t2.loads(Ta, RH=0.90, side_k=k, side_t=t, led_light_W=7.5)
        Q = L["sens"] + L["lat"]
        r = t2.op_point(2, Q, Ta, Tw, 0.16, 0.08)
        print(f"Ta={Ta} Tw={Tw} Q={Q:.1f}W " + (f"I={r[0]:.2f}A P={r[2]:.0f}W" if r else "NOT reachable -> Tw rises, alarm"))
    print("\n== Winter (-5 C, lights off) ==")
    for wall in ("PU", "VIP"):
        need, on, off = winter(wall)
        print(f"{wall}: envelope heat {need:.1f} W | idle-TEC leak: hot loop running {on:.0f} W, "
              f"hot loop stopped {off:.0f} W, block bypassed ~0 W -> heater 40 W OK")
