"""Thermal / power model v4 (baseline v1.3): secondary glycol loop for air cooling.

Loads are split into
  Q_air : chamber air side (chamber envelope, light, ventilation sens+lat, transpiration,
          circulation fan) -> removed by glycol air coil
  Q_w   : nutrient side (cold zone envelope, insulated cold parts, pumps incl. air pump)
Two architectures:
  A  shared dual-circuit cold block, 4 TEC (2 strings); block cold enough for glycol
  B  split: string A (2 TEC) on glycol block, string B (2 TEC) on nutrient block, shared radiator
Coil: coated HVAC evaporator-type coil, wet UA >= 12 W/K required, 20 W/K target (baseline v1.4).
"""
import importlib.util, os, math
_here = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("t2", os.path.join(_here, "thermal_v2.py"))
t2 = importlib.util.module_from_spec(_s); _s.loader.exec_module(t2)
S, R, K = t2.S, t2.R, t2.K
U = t2.U

def split_loads(Ta, T_air=14.0, RH=0.80, vent=8, led_light=7.5, out_dp=26.0, side_k=0.006, side_t=0.02):
    T_bay = Ta + 5
    A_side, A_rear, A_top = 2*0.35*0.45, 0.34*0.45, 0.34*0.35
    A_front, A_win = 0.34*0.45, 0.20*0.30
    ua_ch_amb = A_side*U(side_t, side_k) + (A_front-A_win)*U(0.03, 0.025) + A_win*1.2 + A_top*2.8
    ua_ch_bay = A_rear*U(0.04, 0.025)
    env_air = ua_ch_amb*(Ta-T_air) + ua_ch_bay*(T_bay-T_air)
    mdot = vent/60000*1.2
    vent_s = mdot*1005*(Ta-T_air)
    w_out = t2.w_ratio(out_dp, 1.0) if Ta > out_dp else t2.w_ratio(Ta, 0.8)
    vent_l = max(mdot*(w_out - t2.w_ratio(T_air, RH)), 0)*2.45e6
    q_air = env_air + vent_s + vent_l + led_light + 3.0 + 1.0       # transpiration 3, circ fan 1
    Tw = 13.0
    ua_tank_amb = (0.34*0.19 + 2*0.35*0.19 + 0.34*0.35)*U(0.03, 0.025)
    ua_tank_bay = 0.34*0.19*U(0.04, 0.025)
    q_w = ua_tank_amb*(Ta-Tw) + (ua_tank_bay+0.15)*(T_bay-Tw) + 2.0 + 2.5   # main pump, air pump
    return q_air, q_w, vent_l + 3.0

def group(N, I, Tc_K, Th_K):
    dT = Th_K - Tc_K
    qc = N*(S*I*Tc_K - 0.5*I*I*R - K*dT); P = N*(I*I*R + S*I*dT)
    return qc, P

def solve_A(Ta, Tw, q_air, q_w, UAcoil=5.0, T_air=14.0, Rc=0.08, Rh=0.08):
    """Shared block. Glycol mean temp set by coil: Tg = T_air - q_air/UAcoil.
    Block must be at Tg - Rc_g*q_air (Rc_g = 0.05 glycol channel). Nutrient circuit flow is
    throttled so it only takes q_w (block colder than Tw, fine). Total Q at block temp."""
    Tg = T_air - q_air/UAcoil
    Tblock = min(Tg - 0.05*q_air, Tw - 0.10*q_w)
    Q = q_air + q_w
    for I in [i/200 for i in range(40, 1281)]:
        Th = Ta + 273.15 + 10
        for _ in range(200):
            Tc = Tblock + 273.15 - Rc*Q*0  # Tblock already includes channel drops; Rc = TIM/spreading
            Tc = Tblock + 273.15 - 0.03*Q
            qc, P = group(4, I, Tc, Th)
            Th = 0.5*Th + 0.5*(Ta + 273.15 + Rh*(qc+P))
        if qc >= Q:
            return dict(Tg=Tg, Tblock=Tblock, I=I, P=P, V2S=2*(I*R + S*(Th-Tc)), Th=Th-273.15)
    return dict(Tg=Tg, Tblock=Tblock, I=None)

def solve_B(Ta, Tw, q_air, q_w, UAcoil=5.0, T_air=14.0, Rh=0.08):
    """Split strings, shared radiator (common Th)."""
    Tg = T_air - q_air/UAcoil
    TcA = Tg - 0.05*q_air - 0.06*q_air + 273.15       # glycol channel + TIM/spreading (2 modules)
    TcB = Tw - 0.10*q_w - 0.06*q_w + 273.15
    best = None
    for IA in [i/100 for i in range(20, 641, 2)]:
        for IB in [i/100 for i in range(20, 641, 2)]:
            Th = Ta + 273.15 + 10
            for _ in range(80):
                qa, Pa = group(2, IA, TcA, Th); qb, Pb = group(2, IB, TcB, Th)
                Th = 0.5*Th + 0.5*(Ta + 273.15 + Rh*(qa+Pa+qb+Pb))
            if qa >= q_air and qb >= q_w:
                P = Pa + Pb
                if best is None or P < best["P"]:
                    best = dict(Tg=Tg, IA=IA, IB=IB, P=P, Th=Th-273.15)
                break
    return best

if __name__ == "__main__":
    MISC, CONV, LED = 20.0, 1.08, 17.0
    print("== Baseline v1.4 operating table (UA_coil 20 W/K, RH 0.88, Rh 0.08) ==")
    for Ta, Tw, Tair in [(30, 13, 14.0), (35, 13, 14.0), (38, 13, 15.0), (40, 15, 16.0)]:
        qa, qw, lat = split_loads(Ta, T_air=Tair, RH=0.88)
        qa += 1.6                                  # coil fans (REVIEW_004 C-6)
        a = solve_A(Ta, Tw, qa, qw, UAcoil=20.0, T_air=Tair)
        print(f"Ta={Ta} Tw={Tw} Tair={Tair}: Q_air={qa:.1f} Q_w={qw:.1f} glycol={a['Tg']:.1f}C "
              f"P_TEC={a['P']:.0f}W TOTAL={(a['P']+LED+MISC)*CONV:.0f}W")
    print("\n== UA_coil sensitivity (38 C / 40 C policy points) ==")
    for UAc in (10.0, 12.0, 15.0, 20.0):
        row = []
        for Ta, Tw, Tair in [(38, 13, 15.0), (40, 15, 16.0)]:
            qa, qw, _ = split_loads(Ta, T_air=Tair, RH=0.88); qa += 1.6
            a = solve_A(Ta, Tw, qa, qw, UAcoil=UAc, T_air=Tair)
            row.append(f"{(a['P']+LED+MISC)*CONV:.0f}W" if a["I"] else "n/a")
        print(f"UA={UAc:>4}: 38C {row[0]}  40C {row[1]}")
