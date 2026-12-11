import importlib.util, os
_s = importlib.util.spec_from_file_location("bd_lib", os.path.join(os.path.dirname(os.path.abspath(__file__)), "bd_lib.py"))
bd = importlib.util.module_from_spec(_s); _s.loader.exec_module(bd)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "drawings")
p = bd.Page(1600, 1080, "블록 다이어그램 v6.1 — 1/5 시스템 신호 흐름 (메인 보드 + TEC 모듈 2 + 외부)")

# --- main board zone
# power section summary
p.box(40, 55, 300, 115, "전력 구역 — 메인 보드 (2/5 참조)", ["24 V 입력 보호: LM74700 + LM5069-2", "모듈 load switch ×2: LM5069-1", "12 V / 5 V / 3.3 V-D / 3.3 V-A", "interlock 전용 LDO (24 V 직접)", "PGD → 하류 순차 enable"], 'pwr')
p.tag(345, 80, "24 V bus", '24v')
# interlock
p.box(400, 80, 300, 230, "Interlock (3/5 참조)", ["이산 logic, MCU 독립", "missing-pulse, window comparator", "D-FF latch ×4, power-on trip", "EN = Q ∧ ¬FAULT", "fault 라인 wired-AND", "+ weak pull-down 1 MΩ", "window watchdog (TPS3850급)", "전원 상실 = 전체 차단"], 'ilk')
# STM32
p.box(400, 360, 300, 300, "STM32G474 (실시간 제어)", ["TEC 전류 loop ×2 (≤ 50 Hz)", "DAC ×2 → V_SET_A/B", "ADC: I_SNS, V_OUT, NTC ×7,", "  입력 V/I, 본딩 전류, 밸브 위치", "timer: SYNC 200 kHz (180°),", "  tach ×8, 유량 ×3 capture", "PWM ×18: pump, fan, LED, heater", "SPI: MAX31865 (수온 PT1000)", "백업 수온 PI, RTC + supercap", "GPIO: 밸브 H-bridge, 상태 입력"], 'ctl')
# ESP32
p.box(400, 740, 300, 230, "ESP32 (상위 제어·네트워크)", ["cascade 수온·습도 제어", "외기 feedforward, 운전 정책", "power budget, 경보", "I²C-0 → TCA9548A (센서)", "I²C-1 → 절연 EZO ×4", "UART ↔ STM32, BOOT0·NRST", "Wi-Fi: MQTT, OTA"], 'ctl')
p.wire([(520, 660), (520, 738)], 'sig', "UART 1 Mbps + CRC", 528, 690, arrow='both')
p.wire([(600, 660), (600, 738)], 'sig', "BOOT0, NRST", 608, 712, arrow='start')
p.wire([(520, 358), (520, 312)], 'flt', "WDI, RESET_REQ (≥ 5 ms)", 528, 340, arrow='end')
p.wire([(640, 312), (640, 358)], 'flt', "fault 상태", 648, 330, arrow='end')

# --- left: sensors (non-isolated) feeding a sensor bus
sens = [("수온 PT1000 (flow cell)", ["MAX31865 15-bit, SPI"], 'spi', 395),
        ("NTC ×7 (MCU 모니터)", ["glycol 공급·복귀, hot loop,", "heater, 화분, cap, 모듈"], 'ana', 470),
        ("유량 ×3 / tach ×8", ["hall pulse → Schmitt"], 'sig', 555),
        ("float ×2, tray, 누수 ×2", ["접점·전극"], 'sig', 615),
        ("밸브 end-switch ×4, 위치 ×2", ["접점, 0~10 V"], 'sig', 675)]
for name, lines, net, y in sens:
    p.box(40, y - 22, 260, 22 + 14 * len(lines) + 6, name, lines, 'sen', tsize=12, lsize=10)
p.wire([(300, 395), (398, 395)], 'spi', "SPI", 330, 390)
p.wire([(300, 475), (398, 475)], 'ana', "ADC", 330, 470)
p.wire([(300, 555), (398, 555)], 'sig', "capture", 318, 550)
p.wire([(300, 615), (398, 615)], 'sig', "GPIO", 330, 610)
p.wire([(300, 675), (350, 675), (350, 640), (398, 640)], 'sig', "GPIO·ADC", 306, 670)
# branch to interlock (dedicated buffers / dedicated NTC)
p.box(40, 185, 260, 75, "Interlock 전용 입력", ["hot 블록 NTC A·B, glycol NTC (별도 소자)", "hot 유량·tach (버퍼 2출력 분기)", "float·누수, 밸브 닫힘, 본딩 전류"], 'ilk', tsize=12, lsize=10)
p.wire([(300, 220), (398, 220)], 'flt', "검출 입력", 318, 214)
# bond monitor
p.box(40, 275, 260, 65, "양액 본딩 전류 감시", ["코일(절연 이음) → 2선 → shunt → CHASSIS", "±1 mA·연속성·self-test → HEATER"], 'iso', tsize=12, lsize=10)
p.wire([(300, 295), (398, 295)], 'flt', "trip", 330, 290)
p.wire([(300, 325), (380, 325), (380, 500), (398, 500)], 'ana', "ADC", 306, 340)

# I2C sensors
p.box(40, 760, 300, 120, "TCA9548A I²C mux", ["ch0 챔버: SHT45, SCD41, 잎 IR, 분광", "ch1 외기: PCA9615 diff → SHT45", "ch2 bay: SHT45", "탱크 load cell: HX711 (2선)"], 'sen', tsize=12, lsize=10)
p.wire([(398, 800), (340, 800)], 'i2c', "I²C-0", 350, 794)
p.box(40, 920, 300, 120, "절연 센서 4영역 (5/5 참조)", ["EC: ISO1640 + 1 W 절연 DC-DC", "pH / ORP / DO: ADM3260 ×3", "EZO-EC/pH/ORP/DO (0x64/63/62/61)", "flow cell: DO → pH → ORP → EC"], 'iso', tsize=12, lsize=10)
p.wire([(398, 950), (340, 950)], 'i2c', "I²C-1 (절연)", 342, 944)

# --- right: TEC modules
p.box(960, 60, 280, 180, "TEC driver 모듈 A (4/5 참조)", ["LM5175 DCM + hiccup, 200 kHz", "2.0~28.3 V, 5 A", "V_SET 전류 sink, INA240A1", "독립 OVP 30 V, OC 6 A, 음전류", "MOD_OK (high = 정상)", "EN pull-down (모듈 쪽)"], 'tec')
p.box(960, 270, 280, 150, "TEC driver 모듈 B", ["모듈 A와 동일·호환", "예비 1개 보유", "SYNC 180° 위상"], 'tec')
p.tag(1245, 75, "24 V (LS A)", '24v'); p.tag(1245, 285, "24 V (LS B)", '24v')
for y, s in ((200, 'A'), (380, 'B')):
    p.box(1330, y - 40, 230, 70, f"TEC string {s} (potted HP-127 2S)", [f"hot 블록 TCO 75 °C", "cold 블록 차단 밸브"], 'ext', tsize=12, lsize=10)
    p.wire([(1240, y), (1328, y)], 'pw', "TEC 출력 (잠금형)", 1246, y - 6)
# STM32 -> modules
p.wire([(700, 400), (780, 400), (780, 150), (958, 150)], 'sig', "V_SET_A, SYNC_A", 790, 144)
p.wire([(958, 175), (800, 175), (800, 420), (700, 420)], 'ana', "I_SNS_A, V_OUT_A, NTC_A", 808, 192)
p.wire([(700, 440), (820, 440), (820, 330), (958, 330)], 'sig', "V_SET_B, SYNC_B", 830, 324)
p.wire([(958, 355), (840, 355), (840, 460), (700, 460)], 'ana', "I_SNS_B, V_OUT_B", 848, 372)
# interlock -> modules
p.wire([(700, 100), (958, 100)], 'flt', "EN_A", 720, 94)
p.wire([(700, 120), (740, 120), (740, 300), (958, 300)], 'flt', "EN_B", 746, 296)
p.wire([(958, 125), (900, 125), (900, 200), (702, 200)], 'flt', "MOD_OK_A, PRESENT_A", 712, 214)
p.wire([(958, 395), (920, 395), (920, 230), (702, 230)], 'flt', "MOD_OK_B, PRESENT_B", 712, 244)
# TCO path (second path) -> power section load switch
p.wire([(1445, 160), (1445, 45), (190, 45), (190, 58)], 'flt', "TCO_A·B 루프 → 모듈 load switch UVLO (2차 경로, 수동 소자)", 640, 40, dash=True)

# --- load drivers & actuators
p.box(960, 520, 280, 200, "부하 driver (메인 보드)", ["Heater: HS relay + LS FET", "LED CC ×4", "Pump ×3, coil fan ×2 (24 V PWM)", "Radiator fan ×3, air pump,", "  순환·배기 fan, damper (12 V)", "밸브: 차단 H-bridge ×2,", "  분기 0~10 V ×2"], 'pwr')
p.wire([(700, 560), (958, 560)], 'sig', "PWM ×18, 밸브 지령", 712, 554)
p.wire([(700, 280), (860, 280), (860, 600), (958, 600)], 'flt', "HEATER_EN, PUMP_OK", 952, 594, anchor='end')
p.box(1330, 520, 230, 200, "구동 부하", ["Heater 40 W (겨울)", "LED 4채널 (상부 cap)", "Pump 3 (양액·glycol·hot)", "Coil fan 2, radiator fan 3", "Air pump, 순환·배기 fan", "전동 밸브 4, damper"], 'ext', tsize=12, lsize=10)
p.wire([(1240, 620), (1328, 620)], 'pw', "전력", 1270, 614)
p.wire([(1328, 690), (1260, 690), (1260, 700), (1242, 700)], 'sig', "tach, 밸브 위치", 1250, 712)

# --- camera & server
p.box(960, 800, 280, 90, "카메라 (상부 cap)", ["Pi Zero 2 W + Camera 3 Wide", "24 V 급전 → 현지 5 V buck"], 'ext', tsize=12, lsize=10)
p.wire([(700, 850), (958, 850)], 'sig', "촬영 동기 GPIO", 720, 844)
p.box(1330, 800, 230, 90, "홈서버 (노트북)", ["MQTT broker, 사진 저장", "Google Drive 업로드"], 'ext', tsize=12, lsize=10)
p.wire([(1240, 835), (1328, 835)], 'sig', "Wi-Fi", 1262, 829, dash=True)
p.wire([(700, 900), (900, 900), (900, 930), (1445, 930), (1445, 892)], 'sig', "Wi-Fi (MQTT, OTA)", 920, 924, dash=True)

p.legend(960, 990, [('24v', '24 V 전원'), ('pw', '부하 전력'), ('sig', '디지털 신호'), ('ana', '아날로그'), ('flt', 'interlock·보호 신호'), ('flt_d', '2차 차단 경로 (수동)')])
p.legend(1200, 990, [('i2c', 'I²C'), ('spi', 'SPI'), ('sig_d', '무선')])
p.save(os.path.join(OUT, "bd_v6_p1_system.svg"))
