"""COTS architecture check: TEC -> single-circuit commercial Cu water block (glycol only)
-> glycol loop -> [Ti heat exchanger in nutrient tank] + [air coil].  Compare with custom dual block."""
import importlib.util, os, math
_h=os.path.dirname(os.path.abspath(__file__))
def L(n):
    s=importlib.util.spec_from_file_location(n,os.path.join(_h,n+".py")); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
pt=L("parts_tec"); t4=pt.t4; o=L("optable_v18")
S,R,K=pt.params(*pt.CANDIDATES["TE Tech HP-127-1.4-1.5-74"][:4])
def solve_cots(Ta,Tw,Tair,R_blk,R_hx,Rh,UAc):
    qa,qw,_=t4.split_loads(Ta,T_air=Tair,RH=0.88,led_light=7.5); qa+=1.6; Q=qa+qw
    Tg=min(Tair-qa/UAc, Tw-qw*R_hx)          # glycol mean temp must satisfy both users
    Tblock=Tg-R_blk*Q
    for i in range(20,631):
        I=i/100; Th=Ta+273.15+10
        for _ in range(150):
            Tc=Tblock+273.15-0.03*Q; dT=Th-Tc
            qc=4*(S*I*Tc-0.5*I*I*R-K*dT); P=4*(I*I*R+S*I*dT)
            Th=0.5*Th+0.5*(Ta+273.15+Rh*(qc+P))
        if qc>=Q: return P,I
    return None
ue=o.ua_eff(25,110)
print("case                                   38C total  40C total")
for lab,Rb,Rx,Rh in [("custom dual block (v1.8)",None,None,0.08),
                     ("COTS: block 0.05, Ti HX 0.05, Rh 0.08",0.05,0.05,0.08),
                     ("COTS: block 0.07, Ti HX 0.08, Rh 0.09",0.07,0.08,0.09),
                     ("COTS worst: block 0.08, Ti HX 0.12, Rh 0.10",0.08,0.12,0.10)]:
    out=[]
    for Ta,Tw,Ta2 in [(38,13,15.0),(40,15,16.0)]:
        if Rb is None:
            r=pt.solve(4,S,R,K,Ta,Tw,Ta2,UAc=ue,Imax=6.3); P=r["P"]
        else:
            P,_=solve_cots(Ta,Tw,Ta2,Rb,Rx,Rh,ue)
        out.append((P+17+28)*1.08)
    print(f"{lab:42s} {out[0]:5.0f} W  {out[1]:5.0f} W")
