import importlib.util, os
_s = importlib.util.spec_from_file_location("bd_lib", os.path.join(os.path.dirname(os.path.abspath(__file__)), "bd_lib.py"))
bd = importlib.util.module_from_spec(_s); _s.loader.exec_module(bd)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "drawings")
p = bd.Page(1600, 1080, "블록 다이어그램 v6.1 — 5/5 센서 인터페이스 · 화학 센서 절연 · 양액 접지")

# ESP32 and I2C-0 tree
p.box(40, 70, 200, 130, "ESP32", ["I²C-0: 센서 (mux 경유)", "I²C-1: 화학 (절연 경유)", "GPIO: HX711 (2선)", "UART ↔ STM32", "  (수온 → EZO 온도 보상)"], 'ctl', tsize=13, lsize=10)
p.box(300, 70, 190, 96, "TCA9548A", ["I²C mux, 채널별 케이블 분리", "SHT45 동일 주소(0x44) 분리"], 'sen', tsize=12, lsize=10)
p.wire([(240, 100), (298, 100)], 'i2c', "I²C-0", 248, 94)
p.box(560, 60, 330, 110, "챔버 센서 보드 (ch0)", ["SHT45 0x44 (PTFE 막 캡), SCD41 0x62", "잎 IR MLX90614 0x5A, 분광 AS7341 0x39", "로컬 3.3 V LDO + 47 µF (SCD41 피크)", "conformal coating (감지부 제외), 밀봉 커넥터"], 'sen', tsize=12, lsize=10)
p.wire([(490, 95), (558, 95)], 'i2c', "ch0", 512, 89)
p.box(560, 190, 130, 48, "PCA9615", ["diff I²C (ch1)"], 'sen', tsize=12, lsize=10)
p.box(740, 190, 130, 48, "PCA9615", ["외기 쪽"], 'sen', tsize=12, lsize=10)
p.box(910, 190, 170, 48, "외기 SHT45 0x44", ["앞쪽 아래, 차폐 cap"], 'sen', tsize=12, lsize=10)
p.wire([(490, 130), (520, 130), (520, 214), (558, 214)], 'i2c', "ch1", 524, 180)
p.wire([(690, 214), (738, 214)], 'i2c', "diff", 698, 208, width=2.2)
p.wire([(870, 214), (908, 214)], 'i2c')
p.box(560, 258, 200, 44, "bay SHT45 0x44 (ch2)", [], 'sen', tsize=12)
p.wire([(490, 150), (510, 150), (510, 280), (558, 280)], 'i2c', "ch2", 470, 272)
p.box(300, 320, 190, 56, "HX711 (탱크 아래 소형 보드)", ["24-bit 브리지 ADC"], 'sen', tsize=11, lsize=10)
p.box(560, 320, 200, 56, "로드셀 ×4", ["탱크 받침, 물 보충량·증발량"], 'sen', tsize=12, lsize=10)
p.wire([(558, 348), (492, 348)], 'ana', "브리지", 506, 342)
p.wire([(298, 348), (140, 348), (140, 202)], 'sig', "DOUT/SCK", 150, 342, arrow='end')

# STM32 side
p.box(1300, 70, 270, 120, "STM32G474", ["SPI ← MAX31865 (제어 수온)", "ADC ← NTC ×7 (VREFBUF 2.5 V)", "ADC ← 본딩 전류 모니터", "수온 → ESP32 → EZO 보상"], 'ctl', tsize=13, lsize=10)
p.box(1300, 220, 270, 70, "MAX31865", ["PT1000 3선식, R_ref 4.02 kΩ 0.1%", "15-bit (0.031 °C), open·short fault"], 'sen', tsize=12, lsize=10)
p.wire([(1435, 220), (1435, 192)], 'spi', "SPI", 1442, 210)
p.box(1300, 310, 270, 66, "NTC ×7 → 10 kΩ 분압", ["glycol 공급·복귀, hot loop, heater,", "화분, LED·cap, 모듈 A·B (커넥터)"], 'sen', tsize=12, lsize=10)
p.wire([(1580, 343), (1590, 343), (1590, 130), (1572, 130)], 'ana', arrow='end')
p.wire([(200, 68), (200, 48), (1400, 48), (1400, 68)], 'sig', "UART 1 Mbps + CRC (ESP32 ↔ STM32: 수온 → EZO 온도 보상, 설정·상태)", 620, 43, arrow='both')

# chemical sensors: isolated domains in flow-cell order
p.zone(280, 420, 990, 300, "화학 센서 4영역 개별 절연 (영역 GND 서로·시스템 GND와 연결 없음, slot + creepage ≥ 2.5 mm)", 'iso')
p.wire([(240, 180), (262, 180), (262, 452), (1220, 452)], 'i2c', "I²C-1 (비절연측 공유)", 1000, 446, arrow=None, width=2)
dom = [("DO 영역", "ADM3260", "EZO-DO 0x61", "galvanic DO"), ("pH 영역", "ADM3260", "EZO-pH 0x63", "pH, BNC 차폐"),
       ("ORP 영역", "ADM3260", "EZO-ORP 0x62", "ORP, BNC 차폐"), ("EC 영역", "ISO1640 + 1 W DC-DC", "EZO-EC 0x64", "K 1.0")]
for i, (t, isol, ezo, probe) in enumerate(dom):
    x = 300 + i * 240
    p.wire([(x + 105, 452), (x + 105, 478)], 'i2c')
    p.box(x, 480, 220, 120, t, [f"절연: {isol}", "  (I²C + 절연 전원)", ezo, "입력 보호: pH·ORP는 일반 TVS 금지", "  (GΩ 입력), EC·DO는 저용량 TVS", "차폐 → 영역 GND 한 점"], 'iso', tsize=12, lsize=9)
    p.wire([(x + 110, 600), (x + 110, 650)], 'ana', probe, x + 116, 630)
# flow cell
p.box(300, 652, 1150, 58, "Flow cell (양액 흐름 →)   탐침 간격 ≥ 3 cm, EC를 하류 끝에 (교류 여기 전계 격리), 앞뒤 차단 밸브로 교정·교체", [], 'wht', tsize=12)
for i, s in enumerate(["DO", "pH", "ORP", "EC"]):
    p.box(355 + i * 240, 678, 110, 26, s + " 탐침", [], 'iso', tsize=10)
p.box(1290, 678, 140, 26, "PT1000 (수온)", [], 'sen', tsize=10)
p.wire([(1360, 678), (1360, 600), (1580, 600), (1580, 255), (1572, 255)], 'ana', "3선", 1520, 594)

# grounding
p.zone(30, 740, 1540, 320, "접지 구조 (SELV, PE 없음 — 시스템 GND = 어댑터 0 V, STAR = 메인 보드 입력단 bulk GND 패드 1점)", 'ext', dash=False)
p.o.append('<circle cx="860" cy="960" r="11" fill="#2C2C2A"/>')
p.text(876, 935, "STAR", 11, 500, '#2C2C2A')
gb = [(590, 880, "PGND", ["입력단, TEC 모듈 귀환,", "heater·LED·pump driver"]), (590, 970, "DGND", ["MCU, logic, buck 출력"]),
      (960, 880, "AGND", ["MAX31865, NTC, VREFBUF,", "본딩 증폭기 (3.3 V-A)"]), (960, 970, "ILK_GND", ["interlock LDO·comparator·latch"])]
for x, y, t, l in gb:
    p.box(x, y, 210, 22 + 14 * len(l), t, l, 'wht', tsize=12, lsize=10)
    xe = x + 210 if x < 860 else x
    p.wire([(xe, y + 20), (860, y + 20), (860, 950 if y < 940 else 971)], 'gnd', arrow=None, width=2)
p.box(760, 770, 200, 70, "CHASSIS", ["프레임, radiator, hot loop", "금속, 외피 금속"], 'wht', tsize=12, lsize=10)
p.wire([(860, 840), (860, 878)], 'gnd', arrow=None, width=2)
# bond chain
p.box(50, 770, 230, 120, "양액 (도체)", ["316SS 침지 코일 (양끝 절연 이음,", "  glycol loop와 전기 분리)", "heater 피복 (금속이면 같은 shunt)", "탐침 4 (절연), PT1000 절연 시스", "수위: 기계식 float만 (DC 전극 금지)"], 'iso', tsize=12, lsize=10)
p.box(310, 770, 230, 76, "본딩 2선 (Kelvin) → 100 Ω", ["shunt 하단 → CHASSIS/star 직결", "역병렬 Si diode ≥ 1 A (Schottky 금지)", "본딩 단자 → CHASSIS ESD TVS"], 'iso', tsize=12, lsize=9)
p.wire([(280, 805), (308, 805)], 'gnd', width=2)
p.wire([(425, 846), (425, 1040), (720, 1040), (720, 800), (758, 800)], 'gnd', "shunt 하단 → CHASSIS", 440, 1034, width=2)
p.box(310, 880, 230, 86, "본딩 전류 감시", ["차동 ×10 (Kelvin), ±1 mA window", "→ HEATER_EN 차단, STM32 ADC", "2선 연속성 감시 → fault", "self-test ±1.5 mA 주입 (1일 1회)"], 'ilk', tsize=12, lsize=9)
p.wire([(500, 846), (500, 878)], 'ana')
# isolated grounds
p.box(1240, 780, 310, 150, "절연 영역 GND (연결 없음)", ["ISO_DO, ISO_pH, ISO_ORP, ISO_EC", "각 영역 탐침 기준 전극이 영역 기준", "탐침 차폐: 영역 GND에 AFE 쪽 한 점", "같은 양액 속 기준 전극끼리", "  공통 기준이 되면 판독 왜곡 → 금지"], 'iso', tsize=12, lsize=10, dash=True)
p.o.append('<line x1="1180" y1="860" x2="1238" y2="860" stroke="#A32D2D" stroke-width="1.5" stroke-dasharray="4 3"/>')
p.text(1186, 852, "✕", 14, 500, '#A32D2D')
p.box(990, 770, 230, 80, "glycol loop 누설 감시", ["cold 블록·coil·QD 금속 → 100 Ω", "→ CHASSIS, ±1 mA → 경보·출력 제한", "(TEC 단자 누설, 결로)"], 'ilk', tsize=12, lsize=9)
p.wire([(990, 805), (962, 805)], 'gnd', width=2)
p.legend(1240, 960, [('i2c', 'I²C'), ('spi', 'SPI'), ('ana', '아날로그·탐침'), ('gnd', 'GND·본딩')])
p.save(os.path.join(OUT, "bd_v6_p5_sensor_ground.svg"))
