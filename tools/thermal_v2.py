"""Thermal / power model v2 — layout 40(W) x 60(D) x 75(H) cm, rear service bay.
TEC cooling-only (2 independent strings of 2S), resistive heater for winter.
Same TEC1-12706-class module parameters as tec_model.py.
"""
import math, numpy as np

Vmax, Imax, dTmax, Th0 = 15.4, 6.4, 66.0, 300.0
S = Vmax/Th0; R = (Th0-dTmax)*Vmax/(Imax*Th0); K = (Th0-dTmax)*Vmax*Imax/(2*Th0*dTmax)

def tec(N, I, Ta, Tw, Rc, Rh):
    """N modules carrying current I. Returns Qc, P, Qh, Tc, Th, V per module."""
    Tc, Th = Tw+273.15-5, Ta+273.15+10
    for _ in range(300):
        dT = Th-Tc
        qc = N*(S*I*Tc - 0.5*I*I*R - K*dT)
        P = N*(I*I*R + S*I*dT)
        Tc = 0.5*Tc + 0.5*(Tw+273.15 - Rc*max(qc, 0))
        Th = 0.5*Th + 0.5*(Ta+273.15 + Rh*(qc+P))
    return qc, P, qc+P, Tc-273.15, Th-273.15, I*R + S*(Th-Tc)

def op_point(N, Q, Ta, Tw, Rc, Rh):
    for I in np.linspace(0.2, 6.4, 1241):
        r = tec(N, I, Ta, Tw, Rc, Rh)
        if r[0] >= Q:
            return (I,) + r
    return None

def U(t, k):  # wall U incl. surface films
    return 1/(t/k + 0.17)

def psat(T):  # kPa
    return 0.61094*math.exp(17.625*T/(T+243.04))
def w_ratio(T, RH):  # kg/kg
    p = psat(T)*RH; return 0.622*p/(101.325-p)
def dewpoint(T, RH):
    a, b = 17.62, 243.12; g = math.log(RH)+a*T/(b+T); return b*g/(a-g)

def loads(Ta, T_air=13.5, RH=0.75, side_k=0.025, side_t=0.03, vent_Lpm=8, out_dp=26.0,
          lights_on=True, led_light_W=11.0):
    T_bay = Ta + 5  # rear bay air (chimney-ventilated)
    A_side = 2*0.35*0.45; A_rear = 0.34*0.45; A_top = 0.34*0.35
    A_front = 0.34*0.45; A_win = 0.20*0.30; A_front_op = A_front - A_win
    ua_amb = (A_side*U(side_t, side_k) + A_front_op*U(0.03, 0.025) + A_win*1.2 + A_top*2.8)
    ua_bay = A_rear*U(0.04, 0.025)
    # tank/cold zone (front-lower), 30 mm PU, rear face to bay
    ua_tank_amb = (0.34*0.19 + 2*0.35*0.19 + 0.34*0.35)*U(0.03, 0.025)
    ua_tank_bay = (0.34*0.19)*U(0.04, 0.025)
    ua_cold_parts = 0.15  # insulated pipes, coupling, cold block in bay
    env = (ua_amb+ua_tank_amb)*(Ta-T_air) + (ua_bay+ua_tank_bay+ua_cold_parts)*(T_bay-T_air)
    mdot = vent_Lpm/60000*1.2 if lights_on else 0.0
    vent_sens = mdot*1005*(Ta-T_air)
    w_out = w_ratio(out_dp, 1.0) if Ta > out_dp else w_ratio(Ta, 0.8)
    w_in = w_ratio(T_air, RH)
    vent_lat = max(mdot*(w_out-w_in), 0)*2.45e6
    transp_lat = 3.0 if lights_on else 1.0
    light = led_light_W if lights_on else 0.0
    sens = env + vent_sens + light + 2.0 + 0.5   # pump + internal fans
    lat = vent_lat + transp_lat
    ua_total = ua_amb+ua_bay+ua_tank_amb+ua_tank_bay+ua_cold_parts
    return dict(UA=ua_total, env=env, vent_sens=vent_sens, light=light, sens=sens,
                lat=lat, vent_lat=vent_lat, dp=dewpoint(T_air, RH))

if __name__ == "__main__":
    print(f"module S={S:.4f} R={R:.2f} K={K:.3f}\n")
    for label, k, t in [("PU 30 mm side walls", 0.025, 0.03), ("VIP 20 mm side walls", 0.006, 0.02)]:
        L = loads(40, side_k=k, side_t=t)
        print(f"[{label}] UA={L['UA']:.2f} W/K  env={L['env']:.1f}  vent_sens={L['vent_sens']:.1f}  "
              f"light={L['light']:.0f}  -> sensible={L['sens']:.1f} W, latent={L['lat']:.1f} W "
              f"(vent {L['vent_lat']:.1f}), target dewpoint={L['dp']:.1f} C")
        # dehumidifier fin also removes some sensible heat (~3 W) from chamber air
        Q_main = L['sens'] - 3.0
        for Rc, Rh in [(0.08, 0.08), (0.10, 0.10), (0.10, 0.13)]:
            for Tw in (13, 15):
                r = op_point(4, Q_main, 40, Tw, Rc, Rh)
                if r:
                    I, qc, P, qh, Tc, Th, Vm = r
                    print(f"   main 4 mod (2 strings x 2S) Rc={Rc} Rh={Rh} Tw={Tw}: Q={Q_main:.0f}W "
                          f"I={I:.2f}A P={P:.0f}W COP={qc/P:.2f} Vstring(2S)={2*Vm:.1f}V Th={Th:.0f}C")
                else:
                    print(f"   main Rc={Rc} Rh={Rh} Tw={Tw}: Q={Q_main:.0f}W NOT reachable")
        # dehumidifier: fin target ~5 C, latent + 3 W sensible, hot side in bay (Ta+5)
        Q_dh = L['lat'] + 3.0
        for N_dh, Rc_f, Rh_f in [(1, 0.5, 0.3), (2, 0.3, 0.2)]:
            r = op_point(N_dh, Q_dh, 45, 5 + Rc_f*Q_dh, Rc_f, Rh_f)
            if r:
                I, qc, P, qh, Tc, Th, Vm = r
                print(f"   dehum {N_dh} mod Rc_fin={Rc_f} Rh={Rh_f}: Q={Q_dh:.1f}W I={I:.2f}A P={P:.0f}W "
                      f"COP={qc/P:.2f} Tc={Tc:.1f}C")
            else:
                print(f"   dehum {N_dh} mod Rc_fin={Rc_f} Rh={Rh_f}: Q={Q_dh:.1f}W NOT reachable")
        print()
    # winter heating
    for label, k, t in [("PU", 0.025, 0.03), ("VIP", 0.006, 0.02)]:
        W = loads(-5, side_k=k, side_t=t, lights_on=False)
        print(f"[{label}] winter night (-5 C, lights off): heat needed = {-W["env"]-2.5:.1f} W")
