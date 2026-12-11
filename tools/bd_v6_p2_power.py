import importlib.util, os
_s = importlib.util.spec_from_file_location("bd_lib", os.path.join(os.path.dirname(os.path.abspath(__file__)), "bd_lib.py"))
bd = importlib.util.module_from_spec(_s); _s.loader.exec_module(bd)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "drawings")
p = bd.Page(1600, 1000, "블록 다이어그램 v6.1 — 2/5 Power tree (정상 최대 160 W / 40 °C fallback 170 W, 200 W budget)")

# input chain (left to right)
chain = [("24 V 어댑터", ["외부 KC 240 W", "40 °C derating 확인"], 'ext'),
         ("DC jack + 퓨즈", ["잠금형 ≥ 10 A", "10 A time-lag"], 'pwr'),
         ("TVS ×2 + CM choke", ["SMCJ33A급 (정)", "단방향 (역) / ≥ 10 A"], 'pwr'),
         ("LM74700 + FET", ["역접 보호, 75 V FET", "RDS(on) 2.5~6 mΩ"], 'pwr'),
         ("LM5069-2 + FET", ["R_S 5 mΩ: 9.7~12.3 A", "breaker 16~26 A, P_LIM 45 W", "UVLO 18/20 V, OVLO 30/28 V", "C_TIMER 470 nF, auto-retry"], 'pwr')]
x = 30
for i, (t, l, k) in enumerate(chain):
    w = 200 if i == 4 else 170
    p.box(x, 60, w, 95, t, l, k, tsize=12, lsize=10)
    if i < 4:
        p.wire([(x + w, 105), (x + w + 28, 105)], '24v', width=2.2)
    x += w + 28
# bus
p.wire([(1022, 105), (1120, 105), (1120, 940)], '24v', width=4, arrow=None)
p.text(1128, 125, "24 V bus (bulk 약 1000 µF 합계)", 12, 500, bd.NET['24v'])
p.wire([(920, 157), (920, 195), (1100, 195)], 'flt', "PGD → 하류 converter 순차 enable", 928, 189, dash=True)

# branches from bus (left side of bus going right)
br = [  # y, title, lines, kind, load box
    (230, "모듈 load switch A", ["LM5069-1 (latch), R_S 5 mΩ", "I_LIM 9.7~12.3 A", "UVLO ← TCO_A 직렬 + EN_A pull-down"], 'pwr',
     ("TEC 모듈 A (LM5175)", ["정상 2.96 A / 16.9 V (50 W)", "fallback 4.9 A / 25.6 V (126 W)", "입력 최대 8.2 A @ 18 V"], 'tec')),
    (330, "모듈 load switch B", ["모듈 A와 동일"], 'pwr', ("TEC 모듈 B (LM5175)", ["모듈 A와 동일"], 'tec')),
    (410, "Heater driver", ["HS relay (HEATER_EN) + LS FET", "온도 퓨즈 직렬"], 'pwr', ("Inline heater 40 W", ["겨울 전용, 1.7 A"], 'ext')),
    (480, "LED CC ×4", ["buck CC, Vf < 21 V", "PWM dimming"], 'pwr', ("LED 4채널", ["17 W 정상 / 26 W 최대"], 'ext')),
    (550, "24 V 직결 PWM ×5", ["soft-start, 순차 기동", "PUMP_OK gating, 가지 PTC"], 'pwr', ("Pump ×3 + coil fan ×2", ["13 W / 17 W + 돌입"], 'ext')),
    (620, "밸브 driver", ["차단 H-bridge ×2", "분기 0~10 V ×2 (순차)"], 'pwr', ("전동 밸브 ×4", ["차단 0 W 유지 / 분기 2~6 W"], 'ext')),
    (690, "카메라 급전", ["24 V 케이블 → cap 현지 buck"], 'pwr', ("Pi Zero 2 W + 카메라", ["2.5 W / 4 W"], 'ext')),
    (760, "Interlock LDO", ["60 V 입력 LDO, 3.3 V 50 mA", "전용 fuse"], 'ilk', ("Interlock logic", ["comparator, latch, watchdog", "전원 상실 = 전체 차단"], 'ilk')),
]
for y, t, l, k, (lt, ll, lk) in br:
    h = 22 + 14 * len(l)
    p.box(1150, y, 200, h, t, l, k, tsize=12, lsize=10)
    p.wire([(1120, y + 14), (1148, y + 14)], '24v', width=2)
    hh = 22 + 14 * len(ll)
    p.box(1380, y, 200, hh, lt, ll, lk, tsize=12, lsize=10)
    p.wire([(1350, y + 14), (1378, y + 14)], 'pw', width=1.8)
# BIAS from 12 V to modules
# 12 V / 5 V / 3.3 V tree on left of bus
p.box(820, 230, 220, 78, "12 V buck", ["24 → 12 V, 2 A", "정상 8 W / 최대 12 W"], 'pwr', tsize=12, lsize=10)
p.wire([(1120, 250), (1042, 250)], '24v', width=2)
p.box(560, 230, 230, 106, "12 V 부하", ["Radiator fan ×3 (PWM)", "Air pump, 순환·배기 fan", "Damper", "LM5175 BIAS (모듈 A·B)"], 'ext', tsize=12, lsize=10)
p.wire([(820, 260), (792, 260)], '12v', width=2)
p.box(820, 380, 220, 78, "5 V buck", ["24 → 5 V, 2 A", "정상 3.5 W / 최대 6 W", "+ 절연 소자 1차측 ×4"], 'pwr', tsize=12, lsize=10)
p.wire([(1120, 400), (1042, 400)], '24v', width=2)
p.box(560, 380, 230, 50, "김서림 heater (cap)", ["5 V"], 'ext', tsize=12, lsize=10)
p.wire([(820, 400), (792, 400)], '5v', width=2)
p.box(820, 500, 220, 78, "3.3 V-D buck", ["5 → 3.3 V, 1 A", "ESP32 피크 약 500 mA"], 'pwr', tsize=12, lsize=10)
p.wire([(930, 458), (930, 498)], '5v', width=2)
p.box(560, 470, 230, 120, "3.3 V-D 부하", ["STM32G474, ESP32", "logic, TCA9548A, PCA9615", "MAX31865 (디지털측)", "챔버 센서 보드 (LDO 경유)", "(절연 소자는 5 V 1차측)"], 'ext', tsize=12, lsize=10)
p.wire([(820, 530), (792, 530)], '3v3', width=2)
p.box(820, 620, 220, 78, "3.3 V-A LDO", ["저잡음, 별도 AGND", "VREFBUF 2.5 V (STM32 내부)"], 'pwr', tsize=12, lsize=10)
p.wire([(1000, 458), (1000, 618)], '5v', width=2)
p.box(560, 620, 230, 92, "3.3 V-A 부하", ["RTD AFE (MAX31865 아날로그)", "NTC 분압 ×7 (ratiometric)", "본딩 전류 증폭기"], 'ext', tsize=12, lsize=10)
p.wire([(820, 650), (792, 650)], '3v3', width=2)
# isolated domains
p.zone(30, 230, 500, 330, "절연 영역 전원 (각 영역 GND 독립)", 'iso')
iso = [("EC 영역", ["ISO1640 + 1 W 절연 DC-DC", "EZO-EC 추정 약 50 mA"]), ("pH 영역", ["ADM3260 isoPower 150 mW", "EZO-pH"]),
       ("ORP 영역", ["ADM3260", "EZO-ORP"]), ("DO 영역", ["ADM3260", "EZO-DO"])]
for i, (t, l) in enumerate(iso):
    y = 260 + i * 72
    p.box(60, y, 260, 60, t, l, 'iso', tsize=12, lsize=10)
    p.wire([(818, 440), (440, 440), (440, y + 30), (322, y + 30)], '5v', width=1.4)
p.text(340, 300, "5 V 1차측 (합 약 1~1.5 W)", 10, 500, bd.NET['5v'])
# budget table
p.box(30, 760, 760, 120, "Power budget (×1.08 손실 포함)", [
    "외기 30 °C: 약 96 W   |   35 °C: 약 129 W   |   38 °C: 약 153 W   |   40 °C: 약 156 W (thermal_v20)",
    "40 °C fallback (1 string, LED 소등, 환기 정지): 약 166~170 W",
    "MISC 약 32 W = pump 9~15 + fan + air pump + 분기 밸브 유지 2~6 + 제어·센서·카메라",
    "Power budget manager 상한 200 W, 우선순위: 수온 > 공기 온도 > 제습 > 조명",
    "bus < 21 V → TEC 출력 상한 축소 (메인·모듈 hot-swap 전류 한계 보호)",
    "겨울: heater 40 W + LED + MISC, TEC 정지 (대전력 동시 발생 없음)"], 'wht', tsize=13, lsize=11)
p.legend(830, 800, [('24v', '24 V bus·분기'), ('12v', '12 V'), ('5v', '5 V'), ('3v3', '3.3 V'), ('pw', '부하 전력'), ('flt_d', 'PGD enable')])
p.save(os.path.join(OUT, "bd_v6_p2_power.svg"))
