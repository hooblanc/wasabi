"""Immersion coil sizing (glycol inside, nutrient outside) for the COTS architecture (v1.9).
Inside: PG30 at ~10 C, laminar helical coil -> Dean-enhanced Nu (Manlapaz-Churchill simplified).
Outside: tank water stirred by return flow + air stone, h_o range 300..800 W/m2K."""
import math
nu, k, rho, cp, Pr = 3.5e-6, 0.45, 1030, 3900, 31   # PG30 @ 10 C (approx)
def ua(L, OD, wall, Q_lpm, Dc, h_o, k_w=16):
    ID = OD - 2*wall; A_i = math.pi*ID*L; A_o = math.pi*OD*L
    v = Q_lpm/60000/(math.pi*ID**2/4); Re = v*ID/nu; De = Re*math.sqrt(ID/Dc)
    Nu = max(3.66, 0.913*De**0.476*Pr**0.2) if Re < 2300 else 0.023*Re**0.8*Pr**0.4
    h_i = Nu*k/ID
    R = 1/(h_i*A_i) + math.log(OD/ID)/(2*math.pi*k_w*L) + 1/(h_o*A_o)
    return 1/R, Re, h_i
print("tube      L[m] Q[L/min] h_o  -> UA[W/K]  R[K/W]  Re   h_i")
for OD, wall, name in [(0.0095, 0.0007, '3/8" 316SS'), (0.00635, 0.0007, '1/4" 316SS')]:
    for L in [2, 3, 4, 6]:
        for h_o in [300, 600]:
            u, Re, hi = ua(L, OD, wall, 0.6, 0.15, h_o)
            print(f"{name:10s} {L:4.0f} {0.6:6.1f}  {h_o:4d}  -> {u:6.1f}   {1/u:.3f}  {Re:4.0f} {hi:5.0f}")
