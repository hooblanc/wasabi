import numpy as np
# TEC1-12706 class, derived from datasheet-style maxima (Th=300K)
Vmax, Imax, dTmax, Th0 = 15.4, 6.4, 66.0, 300.0
S = Vmax/Th0
R = (Th0-dTmax)*Vmax/(Imax*Th0)
K = (Th0-dTmax)*Vmax*Imax/(2*Th0*dTmax)
print(f"module: S={S:.4f} V/K, R={R:.2f} ohm, K={K:.3f} W/K")

def solve(N, I, Ta, Tw, Rc, Rh):
    # iterate Tc, Th
    Tc, Th = Tw+273.15-5, Ta+273.15+10
    for _ in range(200):
        dT = Th-Tc
        qc = N*(S*I*Tc - 0.5*I*I*R - K*dT)
        P  = N*(I*I*R + S*I*dT)
        qh = qc+P
        Tc_new = Tw+273.15 - Rc*max(qc,0)
        Th_new = Ta+273.15 + Rh*qh
        Tc = 0.5*Tc+0.5*Tc_new; Th = 0.5*Th+0.5*Th_new
    return qc, P, qh, Tc-273.15, Th-273.15

# enclosure UA
def UA(glass_U):
    glass = 0.1225+0.1575            # top window + front door (m2)
    opaque = 3*0.1575+0.1225         # 3 walls + floor
    U_op = 1/(0.03/0.025 + 0.17)     # 30mm PU + surface films
    tank = 0.165*(1/(0.02/0.025+0.17))
    pipes = 0.15
    return glass*glass_U + opaque*U_op + tank + pipes

for name,gU in [("double glazing",2.8),("triple/low-e",1.2),("vacuum glazing",0.6)]:
    ua=UA(gU)
    load = ua*(38-15) + 7 + 2 + 0.5 + 3 + 1  # env + LED light + pump + fan + latent + vent
    print(f"{name:16s} UA={ua:.2f} W/K  summer load={load:.0f} W  winter heat={ua*(14+5)-7:.0f} W")

print()
for Rh,hs in [(0.15,"air tower 1 fan"),(0.07,"liquid loop+240 rad")]:
  for N in (4,6):
    for Tw in (13,16):
      best=None
      for I in np.linspace(0.5,6,111):
        qc,P,qh,Tc,Thh = solve(N,I,38,Tw,0.08,Rh)
        if best is None or qc>best[1]: best=(I,qc,P,qh,Tc,Thh)
      # current for 40 W
      res=None
      for I in np.linspace(0.3,6,571):
        qc,P,qh,Tc,Thh=solve(N,I,38,Tw,0.08,Rh)
        if qc>=40: res=(I,qc,P,qh,Tc,Thh); break
      s=f"{hs:20s} N={N} Tw={Tw}: Qc_max={best[1]:.0f}W @I={best[0]:.1f}A"
      if res: s+=f" | 40W: I={res[0]:.2f}A P={res[2]:.0f}W COP={res[1]/res[2]:.2f} Th={res[5]:.0f}C Tc={res[4]:.0f}C"
      else: s+=" | 40W: not reachable"
      print(s)
