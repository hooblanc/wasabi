import importlib.util, os
_s = importlib.util.spec_from_file_location("bd_lib", os.path.join(os.path.dirname(os.path.abspath(__file__)), "bd_lib.py"))
bd = importlib.util.module_from_spec(_s); _s.loader.exec_module(bd)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "drawings")
p = bd.Page(1600, 1090, "블록 다이어그램 v6.1 — 3/5 Interlock (MCU 독립 이산 logic) · fault 경로와 latch")

rails = {'A': 520, 'B': 690, 'H': 860, 'P': 1030}
rname = {'A': 'FAULT_A', 'B': 'FAULT_B', 'H': 'FAULT_HTR', 'P': 'FAULT_PUMP'}
det = [("hot loop 유량 missing-pulse", "74LVC1G123, τ = 1/f_trip (1.0 L/min)", 'AB'),
       ("hot pump tach missing-pulse", "같은 회로, 유량 OR tach 상실", 'AB'),
       ("hot 블록 NTC A window", "trip 70 °C, open(2.48 V)·short 판정", 'A'),
       ("hot 블록 NTC B window", "같은 회로", 'B'),
       ("glycol NTC window", "trip 2 °C, open·short 판정", 'AB'),
       ("TCO A 상태", "open = fault (2차 경로와 병행)", 'A'),
       ("TCO B 상태", "", 'B'),
       ("cold 블록 밸브 A", "end-switch 닫힘 또는 지령 불일치", 'A'),
       ("cold 블록 밸브 B", "", 'B'),
       ("MOD_OK_A / PRESENT_A", "PGOOD·OVP·OC·음전류·NTC·LS PGD", 'A'),
       ("MOD_OK_B / PRESENT_B", "", 'B'),
       ("window watchdog WDO", "TPS3850급, 갱신 모드 timeout 연장", 'ABH'),
       ("heater 조건", "탱크 수위·양액 유량·heater NTC window", 'H'),
       ("양액 본딩 > ±1 mA / 연속성 / self-test", "2선 Kelvin, shunt → CHASSIS, 1일 1회 시험", 'H'),
       ("누수 ×2 · tray 넘침", "전극 → comparator", 'ABHP'),
       ("메인 LM5069 fault", "PGD low (UV·OV·breaker)", 'ABHP')]
y0, dy = 92, 42
for i, (t, sub, conn) in enumerate(det):
    y = y0 + i * dy
    p.box(30, y - 19, 380, 38, t, [sub] if sub else [], 'ilk', tsize=11, lsize=9)
    xmax = max(rails[c] for c in conn)
    p.wire([(410, y), (xmax, y)], 'flt', arrow=None, width=1.3)
    for c in conn:
        p.dot(rails[c], y, 'flt', 4)
# rails
for c, x in rails.items():
    p.wire([(x, 60), (x, 770)], 'flt', arrow=None, width=3)
    p.text(x, 54, rname[c], 11, 500, bd.NET['flt'], 'middle')
p.text(1060, 92, "fault 라인: open-drain wired-AND", 11, 500, bd.NET['flt'])
p.text(1060, 108, "pull-up 3.3 V_ILK + weak pull-down 1 MΩ", 10, color=bd.NET['flt'])
p.text(1060, 122, "low = fault, interlock 전원 상실 = 전부 low", 10, color=bd.NET['flt'])

# common control: POR and RESET qualifier
p.box(1120, 520, 440, 64, "Power-on reset supervisor (3.3 V_ILK)", ["출력 → 모든 latch CLR_n (wired-AND) → 전원 투입 = trip"], 'ilk', tsize=12, lsize=10)
p.box(1120, 600, 440, 78, "RESET 자격 판정", ["RC ≥ 1 ms + Schmitt → 모든 latch CLK", "입력: STM32 RESET_REQ (≥ 5 ms 유지) 또는 수동 버튼", "fault가 남아 있으면 CLR이 우선 → reset 무시"], 'ilk', tsize=12, lsize=10)
p.wire([(1120, 552), (1090, 552), (1090, 760), (460, 760), (460, 800)], 'flt', "CLR_n (POR)", 1094, 700, dash=True)
p.wire([(1120, 640), (1100, 640), (1100, 778), (480, 778), (480, 800)], 'sig', "CLK (RESET_Q)", 1104, 735)
for c, x in list(rails.items())[1:]:
    p.wire([(x - 60, 760), (x - 60, 800)], 'flt', arrow='end', dash=True)
    p.wire([(x - 40, 778), (x - 40, 800)], 'sig', arrow='end')
    p.dot(x - 60, 760, 'flt'); p.dot(x - 40, 778, 'sig')

# latches + AND + outputs
outs = {'A': ("EN_A", ["→ 모듈 A LM5175 EN", "  (모듈 쪽 100 kΩ pull-down)", "→ 반전 open-drain:", "  LS A UVLO pull-down"]),
        'B': ("EN_B", ["→ 모듈 B LM5175 EN", "→ 반전 open-drain:", "  LS B UVLO pull-down"]),
        'H': ("HEATER_EN", ["→ relay coil driver", "→ FET gate AND", "  (MCU 지령과 AND)"]),
        'P': ("PUMP_OK", ["→ pump PWM driver", "  enable (3대)"])}
for c, x in rails.items():
    p.box(x - 70, 800, 140, 70, "D-FF (74LVC1G74급)", ["D = 1, PRE_n = 3.3 V", "CLR_n = " + rname[c]], 'ilk', tsize=11, lsize=9)
    p.wire([(x, 770), (x, 798)], 'flt', width=2.5)
    p.box(x - 70, 888, 140, 34, "AND (74LVC1G08)", ["Q ∧ " + rname[c]], 'ilk', tsize=10, lsize=9)
    p.wire([(x, 870), (x, 886)], 'flt')
    p.dot(x, 788, 'flt'); p.wire([(x, 788), (x + 84, 788), (x + 84, 905), (x + 72, 905)], 'flt', arrow='end')
    t, l = outs[c]
    p.box(x - 70, 940, 140, 22 + 14 * len(l), t, l, 'wht', tsize=12, lsize=9)
    p.wire([(x, 922), (x, 938)], 'flt')

# second path
p.zone(1120, 160, 440, 330, "2차 차단 경로 (수동 소자, MCU·logic·전원 독립)", 'ilk', dash=False)
p.box(1140, 190, 180, 60, "hot 블록 TCO A", ["bimetal NC 75 °C ±3 °C"], 'ext', tsize=12, lsize=10)
p.box(1140, 280, 180, 60, "hot 블록 TCO B", ["bimetal NC 75 °C ±3 °C"], 'ext', tsize=12, lsize=10)
p.box(1360, 190, 180, 60, "LS A: LM5069-1", ["UVLO 분압 상단에 TCO 직렬"], 'pwr', tsize=12, lsize=10)
p.box(1360, 280, 180, 60, "LS B: LM5069-1", ["UVLO 분압 상단에 TCO 직렬"], 'pwr', tsize=12, lsize=10)
p.wire([(1320, 220), (1358, 220)], 'flt', dash=True)
p.wire([(1320, 310), (1358, 310)], 'flt', dash=True)
p.text(1140, 372, "TCO 개방 → UVLO = 0 → gate off → 모듈 무전원", 11, 500, bd.NET['flt'])
p.text(1140, 390, "TCO 재접촉 시: TCO 상태가 latch에 들어가 EN·UVLO", 10, color=bd.NET['flt'])
p.text(1140, 404, "  pull-down 유지 → 자동 재기동 없음", 10, color=bd.NET['flt'])
p.text(1140, 424, "trip 순서: 전기 70 °C → TCO 75 °C → 모듈 최대 80 °C", 10, color=bd.NET['flt'])
p.text(1140, 444, "interlock 전원 상실 시: EN은 차단, LS UVLO pull-down은", 10, color=bd.NET['flt'])
p.text(1140, 458, "  해제(모듈 입력 통전, driver 정지 → 위험 없음)", 10, color=bd.NET['flt'])
p.legend(1120, 1010, [('flt', 'fault 라인·EN'), ('flt_d', 'CLR_n (POR)'), ('sig', 'CLK (reset)')])
p.save(os.path.join(OUT, "bd_v6_p3_interlock.svg"))
