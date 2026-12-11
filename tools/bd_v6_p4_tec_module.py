import importlib.util, os
_s = importlib.util.spec_from_file_location("bd_lib", os.path.join(os.path.dirname(os.path.abspath(__file__)), "bd_lib.py"))
bd = importlib.util.module_from_spec(_s); _s.loader.exec_module(bd)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "drawings")
p = bd.Page(1600, 1060, "블록 다이어그램 v6.1 — 4/5 TEC driver 모듈 (LM5175 4-switch buck-boost, string당 1개)")

# connector (left)
p.box(30, 70, 190, 960, "J1 모듈 커넥터", ["keyed, GND 먼저 / EN·PRESENT 마지막"], 'wht', tsize=12, lsize=9)
pins = [(110, "24 V ×3", '24v'), (150, "GND ×3 (PGND)", 'gnd'), (190, "12 V (BIAS)", '12v'), (680, "EN", 'flt'), (760, "V_SET", 'sig'),
        (800, "SYNC", 'sig'), (900, "I_SNS", 'ana'), (920, "V_OUT_MON", 'ana'), (940, "MOD_OK", 'flt'), (960, "NTC", 'ana'),
        (985, "PRESENT (GND strap, 짧은 핀)", 'gnd'), (1008, "AGND sense", 'gnd')]
for y, s, net in pins:
    p.text(212, y + 4, s, 10, 500, bd.NET[net], 'end')

# power stage
p.box(300, 80, 120, 72, "C_IN", ["50 V 10 µF ×4", "+ 100 µF hybrid"], 'pwr', tsize=12, lsize=10)
p.wire([(220, 110), (298, 110)], '24v', width=2.2)
p.box(500, 80, 100, 50, "Q1 (HS1)", ["60 V, ≤ 8 mΩ"], 'pwr', tsize=11, lsize=9)
p.box(500, 200, 100, 50, "Q2 (LS1)", ["60 V"], 'pwr', tsize=11, lsize=9)
p.box(860, 80, 100, 50, "Q4 (HS2)", ["60 V"], 'pwr', tsize=11, lsize=9)
p.box(860, 200, 100, 50, "Q3 (LS2)", ["60 V"], 'pwr', tsize=11, lsize=9)
p.wire([(420, 100), (498, 100)], 'pw', width=2)
p.wire([(550, 130), (550, 198)], 'pw', width=2, arrow=None); p.dot(550, 165, 'pw'); p.text(556, 178, "SW1", 10, 500, bd.NET['pw'])
p.wire([(910, 130), (910, 198)], 'pw', width=2, arrow=None); p.dot(910, 165, 'pw'); p.text(916, 178, "SW2", 10, 500, bd.NET['pw'])
p.box(650, 145, 160, 42, "L 15 µH", ["합금 분말, I_sat(30%) ≥ 18 A"], 'pwr', tsize=11, lsize=9)
p.wire([(550, 165), (648, 165)], 'pw', width=2, arrow=None); p.wire([(810, 165), (910, 165)], 'pw', width=2, arrow=None)
p.box(650, 290, 160, 40, "R_CS 10 mΩ", ["CS–CSG, Kelvin"], 'pwr', tsize=11, lsize=9)
p.wire([(575, 250), (575, 310), (648, 310)], 'pw', width=1.8, arrow=None)
p.wire([(885, 250), (885, 310), (812, 310)], 'pw', width=1.8, arrow=None)
p.wire([(770, 330), (770, 352)], 'gnd', arrow=None); p.tag(770, 360, "PGND", 'gnd')
p.wire([(220, 150), (260, 150), (260, 360), (300, 360)], 'gnd', arrow=None); p.tag(300, 360, "PGND", 'gnd')
p.box(1030, 80, 160, 72, "C_OUT", ["50 V 10 µF ×4", "+ 100 µF 50 V polymer ×2"], 'pwr', tsize=12, lsize=10)
p.wire([(960, 100), (1028, 100)], 'pw', width=2)
p.box(1030, 190, 160, 42, "R_ISNS 8 mΩ", ["4단자, ISNS + INA240 공용"], 'pwr', tsize=11, lsize=9)
p.wire([(1110, 152), (1110, 188)], 'pw', width=2)
p.box(1320, 80, 250, 90, "TEC string (J2 잠금형 ≥ 6 A)", ["potted HP-127 ×2 직렬", "전기 저항 약 4 Ω + Seebeck", "ripple ≤ 0.5 % (2차 LC 없음)"], 'ext', tsize=12, lsize=10)
p.wire([(1190, 211), (1250, 211), (1250, 125), (1318, 125)], 'pw', "ferrite + 1 µF", 1196, 205, width=2)
p.box(1320, 195, 250, 62, "hot 블록 TCO 75 °C", ["J1 TCO 루프 2핀 → 메인 LS UVLO", "(모듈 회로와 전기적으로 무관)"], 'ilk', tsize=12, lsize=10)
p.wire([(1445, 257), (1445, 285), (1580, 285), (1580, 1040), (120, 1040), (120, 1032)], 'flt', "TCO 루프 → J1", 1300, 1034, dash=True)

# controller
p.box(470, 390, 520, 210, "LM5175 (MODE = DCM + hiccup)", [
    "HDRV1/LDRV1 → Q1/Q2, HDRV2/LDRV2 → Q4/Q3 (60 V FET, Q_g ≤ 20 nC)",
    "CS/CSG ← R_CS 10 mΩ: buck valley 5.3~9.8 A, boost peak 11.9~22 A",
    "ISNS± ← R_ISNS 8 mΩ: 평균 전류 제한 5.4 / 6.25 / 7.1 A",
    "FB ← 분압 + V_SET 전류 sink,  OVP(FB 기준) + 독립 OVP 별도",
    "BIAS ← 12 V,  VCC 1 µF,  EN/UVLO ← EN 조건부",
    "RT ≈ 175 kHz,  RT/SYNC ← SYNC 200 kHz (A/B 180°)",
    "SS 68 nF (10.9 ms),  SLOPE 220 pF,  MODE 49.9 kΩ",
    "COMP: R_c 549 Ω, C_c 330 nF, C_c2 2.7 nF (f_c ≈ 4 kHz)",
    "PGOOD → MOD_OK 논리 (핀 기능 datasheet 확인)"], 'tec', tsize=13, lsize=10)
p.wire([(485, 388), (485, 115), (498, 115)], 'sig', "HDRV1", 420, 300, lcolor=bd.NET['sig'])
p.wire([(525, 388), (525, 252)], 'sig', "LDRV1", 490, 280)
p.wire([(935, 388), (935, 252)], 'sig', "LDRV2", 940, 280)
p.wire([(975, 388), (975, 115), (962, 115)], 'sig', "HDRV2", 980, 300)
p.wire([(690, 330), (690, 388)], 'ana', "CS/CSG", 640, 350, arrow='end')
p.wire([(1110, 232), (1110, 450), (992, 450)], 'ana', "ISNS±", 1000, 444)
p.wire([(220, 190), (440, 190), (440, 470), (468, 470)], '12v', "BIAS", 444, 460)

# EN conditioning
p.box(250, 640, 180, 90, "EN 조건부", ["100 kΩ pull-down (모듈 쪽)", "1 µs RC", "OVP·OC·음전류 open-drain", "  → EN pull-down"], 'ilk', tsize=12, lsize=9)
p.wire([(220, 680), (248, 680)], 'flt')
p.wire([(340, 640), (340, 520), (468, 520)], 'flt', "EN/UVLO", 344, 512)
# FB / V_SET
p.box(600, 640, 420, 100, "FB · V_SET (기본값 = 최소 출력)", ["FB 분압 R_t 100 kΩ / R_b 66.5 kΩ → V_OUT,min 2.0 V", "V_SET → 10:1 분압 → op-amp → NPN + R_e 1.24 kΩ → FB 전류 sink", "V_OUT = 2.0 + (V_SET/10)/R_e × R_t  (2.0~28.3 V, 6.4 mV/LSB)", "DAC 0 V·Hi-Z·op-amp 전원 상실 → 모두 2.0 V"], 'ctl', tsize=12, lsize=10)
p.wire([(220, 760), (700, 760), (700, 742)], 'sig')
p.wire([(800, 640), (800, 602)], 'sig', "FB", 806, 626)
p.wire([(220, 800), (455, 800), (455, 560), (468, 560)], 'sig', "SYNC", 380, 794)

# right column: sensing & protection
p.box(1060, 300, 230, 70, "INA240A1 (20 V/V)", ["R_ISNS 양단, REF1→VS, REF2→GND", "I_SNS = 1.65 V + 0.16 V/A"], 'ana' if False else 'iso', tsize=12, lsize=10)
p.wire([(1150, 232), (1150, 298)], 'ana', arrow='end')
p.box(1060, 400, 230, 80, "Comparator", ["과전류 6.0 A (2.61 V)", "음전류 −0.2 A (1.618 V)", "임계 = VS 분압 (ratiometric)"], 'ilk', tsize=12, lsize=10)
p.wire([(1175, 370), (1175, 398)], 'ana')
p.box(1320, 300, 250, 66, "독립 OVP", ["V_OUT 별도 분압 → comparator 30 V", "FB 경로 고장과 무관"], 'ilk', tsize=12, lsize=10)
p.box(1320, 400, 250, 98, "MOD_OK 논리 (push-pull)", ["PGOOD ∧ ¬OVP ∧ ¬OC ∧ ¬음전류", "∧ 모듈 NTC 정상", "high = 정상, 메인 쪽 pull-down", "→ 커넥터 빠짐 = fault"], 'ilk', tsize=12, lsize=10)
p.wire([(1445, 366), (1445, 398)], 'flt')
p.wire([(1290, 440), (1318, 440)], 'flt')
p.box(1320, 530, 250, 56, "V_OUT 모니터 분압", ["→ V_OUT_MON (open 판정, Seebeck)"], 'ana' if False else 'iso', tsize=12, lsize=10)
p.box(1060, 520, 230, 50, "3.3 V LDO (입력 ≥ 60 V)", ["24 V → INA240·comparator·논리"], 'pwr', tsize=12, lsize=9)
p.box(1060, 590, 230, 46, "모듈 NTC", ["FET·인덕터 근처"], 'sen', tsize=12, lsize=9)
p.wire([(1060, 440), (1046, 440), (1046, 620), (400, 620), (400, 638)], 'flt', "OVP·OC·음전류 → EN pull-down", 600, 614)
p.wire([(1320, 333), (1300, 333), (1300, 380), (1046, 380), (1046, 440)], 'flt', arrow=None)
# outputs to connector along bottom channel
p.wire([(1060, 335), (1036, 335), (1036, 900), (222, 900)], 'ana', "I_SNS", 980, 894)
p.wire([(1320, 558), (1306, 558), (1306, 920), (222, 920)], 'ana', "V_OUT_MON", 1220, 914)
p.wire([(1570, 450), (1590, 450), (1590, 940), (222, 940)], 'flt', "MOD_OK", 1500, 934)
p.wire([(1060, 613), (1052, 613), (1052, 960), (222, 960)], 'ana', "NTC", 980, 954)
p.legend(600, 790, [('24v', '24 V 입력'), ('pw', '전력 경로'), ('12v', '12 V BIAS'), ('sig', '게이트·제어 신호')])
p.legend(800, 790, [('ana', '측정 아날로그'), ('flt', '보호·EN·MOD_OK'), ('flt_d', 'TCO 루프 (2차 경로)'), ('gnd', 'GND')])
p.save(os.path.join(OUT, "bd_v6_p4_tec_module.svg"))
