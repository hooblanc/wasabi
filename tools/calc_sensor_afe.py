"""Detail design calc 03: sensor AFE & grounding (bond-current monitor, PT1000, NTC monitor, I2C budget)."""
import math
print("== Bond-current monitor (coil bond -> GND) ==")
Rsh=100.0; G=10.0; Vref=1.65
for I in (-1e-3,-0.5e-3,0,0.5e-3,1e-3): print(f"I {I*1e3:+.1f} mA -> Vsh {I*Rsh*1e3:+.0f} mV -> Vout {Vref+G*I*Rsh:.3f} V")
for Rsol in (100,300,1000):
    If=24/Rsol; print(f"fault: heater 24 V to solution via {Rsol} ohm -> {If*1e3:.0f} mA; shunt clamped by antiparallel diodes (~0.7 V), diode P {0.7*If*1e3:.0f} mW")
print("== PT1000 via MAX31865 (Rref 4.02k, 15-bit) ==")
R0=1000; A=3.9083e-3
for T in (5,13,16,25):
    R=R0*(1+A*T); code=R/4020*32768; print(f"T {T:>2} C: R {R:.1f} ohm, code {code:.0f}, LSB {4020/32768/ (R0*A):.4f} C")
print("PT1000 class A tolerance at 13 C: +/-", round(0.15+0.002*13,3), "C -> 1-point calibration against reference to reach +/-0.1 C")
print("== NTC monitor via STM32 ADC (10k B3950, 10k pull-up to VREFBUF 2.5 V, 12-bit + 16x oversampling) ==")
B,R25=3950,10e3
Rn=lambda T:R25*math.exp(B*(1/(T+273.15)-1/298.15))
for T in (2,10,13,50,70):
    v=2.5*Rn(T)/(Rn(T)+10e3); s=abs(2.5*Rn(T+0.5)/(Rn(T+0.5)+10e3)-2.5*Rn(T-0.5)/(Rn(T-0.5)+10e3))
    print(f"T {T:>2} C: V {v:.3f} V, {s*1e3:.1f} mV/K -> 14-bit eff LSB {2.5/16384/s:.3f} C")
print("== Isolated EZO power budget vs ADM3260 isoPower 150 mW ==")
for name,mA in (("EZO-EC (typ, verify)",50),("EZO-pH (verify)",18),("EZO-ORP (verify)",18),("EZO-DO (verify)",15)):
    P=3.3*mA/1000; print(f"{name}: {mA} mA @3.3 V = {P*1e3:.0f} mW -> {'OK' if P<0.15*0.8 else 'MARGINAL'} (80% of 150 mW)")
