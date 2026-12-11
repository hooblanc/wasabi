# Generates wasabi_block_diagram_v5.svg (CIRCUIT_ARCH_v3)
F='font-family="Noto Sans CJK KR, Malgun Gothic, sans-serif"'
C={'coral':('#FAECE7','#993C1D','#4A1B0C'),'purple':('#EEEDFE','#534AB7','#26215C'),'teal':('#E1F5EE','#0F6E56','#04342C'),
   'gray':('#F1EFE8','#5F5E5A','#2C2C2A'),'amber':('#FAEEDA','#854F0B','#412402'),'red':('#FCEBEB','#A32D2D','#501313'),'blue':('#E6F1FB','#185FA5','#042C53')}
o=[]
def esc(t): return t.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def box(x,y,w,h,title,lines=(),c='gray',dash=False,rx=6):
    f,s,t=C[c]; d=' stroke-dasharray="6 4"' if dash else ''
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{f}" stroke="{s}" stroke-width="1"{d}/>')
    o.append(f'<text x="{x+10}" y="{y+20}" {F} font-size="14" font-weight="500" fill="{t}">{title}</text>')
    for i,l in enumerate(lines):
        o.append(f'<text x="{x+10}" y="{y+40+i*17}" {F} font-size="12" fill="{s}">{esc(l)}</text>')
def zone(x,y,w,h,title,c,dash=False):
    f,s,t=C[c]; d=' stroke-dasharray="7 4"' if dash else ''
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="none" stroke="{s}" stroke-width="1.2"{d}/>')
    o.append(f'<text x="{x+12}" y="{y+18}" {F} font-size="13" font-weight="500" fill="{t}">{title}</text>')
def arr(pts,label=None,lx=None,ly=None,color='#444441',dash=False,both=False):
    d=' stroke-dasharray="5 3"' if dash else ''
    ms=' marker-start="url(#a)"' if both else ''
    o.append(f'<polyline points="{" ".join(f"{a},{b}" for a,b in pts)}" fill="none" stroke="{color}" stroke-width="1.4"{d}{ms} marker-end="url(#a)"/>')
    if label: o.append(f'<text x="{lx}" y="{ly}" {F} font-size="11" fill="{color}">{label}</text>')
W,H=1500,1000
o.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="#fff"/>')
o.append('<defs><marker id="a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5"/></marker></defs>')
o.append(f'<text x="20" y="32" {F} font-size="18" font-weight="500" fill="#2C2C2A">고추냉이 스마트팜 회로 블록 다이어그램 v5 — 메인 보드 1장 + TEC driver 모듈 2개 (ARCH v3.4, DETAIL_01 v1.3, DETAIL_02 v1.1)</text>')
# external left
box(20,90,180,64,'24 V 어댑터',['외부 KC 240 W, 잠금형'],'gray')
box(20,300,180,420,'센서 (보드 외부)',['SHT45 ×3 챔버·외기·bay','  (외기: diff. I²C)','SCD41 CO₂','잎 IR 온도, 분광','화분 온도','PT1000 수온 (제어용)','glycol·hot loop 온도','유량 pulse ×3','탱크 load cell','float·tray 수위, 누수','문 열림, damper 위치','밸브 end-switch ×2','분기 밸브 위치 ×2','hot·glycol NTC (보호)','LED·cap NTC','양액 본딩선 (코일)','EC·pH·ORP·DO 탐침'],'blue')
box(20,820,180,70,'홈서버 (노트북)',['MQTT, 사진 업로드'],'gray')
# main board
zone(220,60,920,910,'메인 보드 (4층, 구역 분리, conformal coating)','gray')
zone(240,90,880,300,'전력 구역','coral')
box(260,120,210,118,'입력단',['퓨즈 10 A T, TVS ×2, CM choke','LM74700 + FET (75 V, 역접)','LM5069-2: RS 5 mΩ, 45 W','UVLO 18/20 V, OVLO 30/28 V'],'coral')
box(490,120,200,118,'12 V 부하 driver',['radiator fan 3 (PWM)','air pump, 순환·배기 fan','damper','가지별 PTC'],'coral')
box(710,120,190,118,'모듈 load switch ×2',['LM5069-1 (latch), RS 5 mΩ','UVLO ← TCO 직렬, EN pull-dn','정비 모드 무전원화','bus < 21 V → TEC 상한 축소'],'coral')
box(920,120,180,118,'5 V / 3.3 V',['PGD 이후 순차 enable','5 V buck 2 A, 3.3 V-D 1 A','3.3 V-A LDO (센서)','interlock LDO (24 V 직접)'],'coral')
o.append(f'<line x1="260" y1="270" x2="1100" y2="270" stroke="#993C1D" stroke-width="4"/>')
o.append(f'<text x="1010" y="262" {F} font-size="12" font-weight="500" fill="#993C1D">24 V bus</text>')
arr([(365,238),(365,268)],color='#993C1D')
box(260,292,150,86,'12 V buck',['24 → 12 V, 2 A'],'coral')
box(420,292,150,86,'Heater driver',['HS relay + LS FET','온도 퓨즈 직렬'],'coral')
box(580,292,150,86,'LED CC ×4',['buck CC, 최대 26 W','Vf < 21 V'],'coral')
box(740,292,170,86,'Pump·coil fan ×5',['24 V PWM + tach','soft-start, 순차 기동'],'coral')
box(920,292,180,86,'밸브 driver ×4',['차단: H-bridge ×2','분기: 0~10 V ×2'],'coral')
# control
zone(240,410,430,250,'제어 구역','purple')
box(258,440,200,205,'STM32G474',['TEC 전류 loop ×2 (≤ 50 Hz)','DAC → V_SET (전류 sink)','ADC 18, capture 11','PWM 18, GPIO 약 33','수온 RTD + 백업 PI','RESET_REQ (≥ 5 ms 유지)','RTC + supercap','SWD / BOOT0·NRST'],'purple')
box(478,440,180,205,'ESP32',['cascade·습도 제어','feedforward, 정책','power budget','I²C: SHT45, SCD41','EZO 절연 I²C ×4','MQTT / OTA','STM32 펌웨어 갱신','카메라 촬영 동기'],'purple')
arr([(458,500),(478,500)],both=True,color='#534AB7')
o.append(f'<text x="424" y="656" {F} font-size="11" fill="#534AB7">UART + CRC</text>')
# interlock
zone(690,410,430,250,'Interlock 구역 (MCU 독립, 이산 logic)','red')
box(708,440,240,205,'검출',['유량·tach missing-pulse','hot NTC 70 °C, glycol 2 °C','  (window, open·short trip)','TCO, MOD_OK A·B','밸브 end-switch·불일치','누수·tray, 메인 hot-swap','본딩 전류 > 1 mA','heater 수위·유량·과온','watchdog (갱신 시 연장)'],'red')
box(960,440,145,205,'Latch → 출력',['D-FF ×4, CLR = fault','power-on = trip','RESET ≥ 1 ms 자격','EN = Q ∧ ¬FAULT','EN_A, EN_B','HEATER_EN, PUMP_OK','pull-down 1 MΩ'],'red')
arr([(948,540),(958,540)],color='#A32D2D')
# isolated zone
zone(240,680,880,270,'절연 센서 구역 (slot 분리, 탐침 커넥터는 보드 가장자리)','teal',dash=True)
box(258,715,200,150,'EC 영역',['절연 DC-DC','절연 I²C','EZO-EC (소켓)','ESD TVS, 차폐'],'teal')
box(474,715,200,150,'pH 영역',['절연 DC-DC','절연 I²C','EZO-pH (소켓)','ESD TVS, 차폐 BNC'],'teal')
box(690,715,200,150,'ORP 영역',['절연 DC-DC','절연 I²C','EZO-ORP (소켓)','ESD TVS, 차폐 BNC'],'teal')
box(906,715,196,150,'DO 영역',['절연 DC-DC','절연 I²C','EZO-DO (소켓)','ESD TVS, 차폐'],'teal')
o.append(f'<text x="260" y="900" {F} font-size="12" fill="#0F6E56">4영역 개별 절연, slot 아래 전 층 동박 제거, creepage ≥ 2.5 mm. 양액 기준 전위: 침지 코일 → 시스템 GND 한 점 본딩 (전류 감시는 interlock 구역)</text>')
o.append(f'<text x="260" y="920" {F} font-size="12" fill="#0F6E56">전력 구역 SW node·인덕터와 최대 이격 (보드 반대편)</text>')
arr([(568,645),(568,712)],'절연 I²C ×4',576,673,color='#0F6E56')
# left links
arr([(200,122),(258,160)],color='#993C1D')
arr([(200,505),(256,505)],color='#185FA5')
arr([(220,855),(200,855)],'Wi-Fi',150,848,color='#5F5E5A',dash=True)
# TEC modules
box(1170,90,310,250,'TEC driver 모듈 A',['LM5175 DCM+hiccup, 200 kHz SYNC','2.0~28.3 V, 5 A, 60 V FET ×4','L 15 µH 합금분말 (Isat ≥ 18 A)','R_CS 10 mΩ, ISNS 8 mΩ + INA240A1','fc 4 kHz: Rc 549 Ω, Cc 330 nF','V_SET 전류 sink, 기본 2.0 V','OVP 30 V, OC 6.0 A, 음전류 −0.2 A','BIAS ← 12 V, LDO ≥ 60 V, ripple ≤ 0.5 %','hot 블록 TCO 75 °C → load switch','→ TEC string A (potted HP-127 2S)'],'amber')
box(1170,360,310,250,'TEC driver 모듈 B',['모듈 A와 동일 (호환, 예비 1개)','SYNC 180° 위상, BIAS ← 12 V','EN_B ← interlock (모듈 pull-down)','V_SET_B ← STM32 DAC','I_SNS_B, V_OUT_B → STM32','hot 블록 TCO 75 °C → load switch','→ TEC string B (potted HP-127 2S)'],'amber')
arr([(1140,200),(1168,200)],color='#854F0B',both=True)
arr([(1140,470),(1168,470)],color='#854F0B',both=True)
box(1170,630,310,170,'구동 부하',['Heater 40 W (겨울)','LED 4채널 (상부 cap)','Pump 3 (양액·glycol·hot)','Coil fan 2, radiator fan 3','Air pump, 순환·배기 fan','전동 밸브 4, damper'],'gray')
arr([(1140,715),(1168,715)],color='#5F5E5A')
box(1170,820,310,110,'카메라 (상부 cap)',['Pi Zero 2 W + Camera 3 Wide','24 V 급전 → 현지 5 V buck','GPIO 촬영 동기, Wi-Fi 업로드'],'gray')
arr([(1140,875),(1168,875)],color='#5F5E5A')
o.append(f'<text x="20" y="985" {F} font-size="12" fill="#5F5E5A">IC는 후보 (datasheet 확인 후 확정). 2차 차단: hot 블록 bimetal TCO 75 °C → 모듈 load switch UVLO (수동 소자, MCU·logic 독립). RTC backup은 supercap (배터리 없음). 예비: 메인 보드 1 + TEC 모듈 1.</text>')
o.append('</svg>')
open('drawings/wasabi_block_diagram_v5.svg','w').write("\n".join(o))
