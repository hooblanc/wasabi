# 회로 상세 01 v1.5 — 입력 보호 · TEC 모듈 보호 · 이중 interlock (2026-12-11)

v1.5: REVIEW_017 — 입력 퓨즈 **15 A T(32 V DC 이상) + 입력 커넥터 ≥ 15 A**(10 A는 7.1 A 연속에서 derating 초과), 출력 범위 2.0 V 기준으로 정리, MOD_OK blanking·EN 직렬 저항(TEC 모듈 회로도 rev A)

v1.4: 본딩 관련 fault 행 정리(양액 본딩 연속성·self-test, glycol loop 누설은 별도 경보 — DETAIL_03 v1.1). v1.3: 모듈 load switch R_S 6 → **5 mΩ**(저입력 fallback 7.3~8.2 A, DETAIL_02 §6-1), bus < 21 V 출력 상한 정책. v1.2: TCO 80 → **75 °C**(HP 계열 최대 운전 온도 80 °C, DETAIL_02 §0), V_SET 최소 출력 1.0 → **2.0 V**($R_b$ 66.5 kΩ, $R_e$ 1.24 kΩ — loop 이득 문제, DETAIL_02 §0)

v1.1: REVIEW_014(L-1~L-7) 반영 — hot NTC trip 70 °C·TCO 80 °C, V_SET을 전압-전류 sink 방식으로 변경(DAC 0 V·Hi-Z 모두 최소), 모듈 과전류 6.0 A comparator, P_LIM 45 W·PGD 이후 하류 enable, fault 라인 weak pull-down·PRE_n·RESET_REQ 자격 판정, watchdog 갱신 모드, fault 표·퓨즈 협조 보완. L-5의 1 MΩ bias는 효과가 거의 없어 채택하지 않음(§3-2)

기준: CIRCUIT_ARCH_v3.1. 계산: `tools/calc_input_interlock.py`. datasheet 수치는 2026-12-11 조회본 기준이며, 최종 revision으로 재확인한다.

## 0. 이번 단계의 설계 변경

### 0-1. TEC driver: LM5176 → **LM5175** (REVIEW_012 J-2 해결)
- LM5176 datasheet는 CCM 동작만 기술하고, MODE 핀은 hiccup 선택만 함 → **DCM(diode emulation) 불가**. CCM에서는 인덕터 전류가 양방향이라, 정지 TEC의 Seebeck 전압(약 4 V)보다 낮은 지령에서 **역전류(cold면 가열, 입력 역급전)**가 생길 수 있음
- LM5175: MODE 핀으로 **CCM/DCM 선택**. DCM에서는 인덕터 전류가 0이 되면 동기 FET를 꺼서 diode처럼 동작. soft-start 중에는 pre-biased 출력에서 역전류가 흐르지 않게 막음
- LM5175 정격: VIN 3.5~42 V(abs 60 V), VOUT 0.8~55 V, 100~600 kHz, 외부 SYNC, ISNS 평균 전류 제한(50 mV), FB 기준 OVP → 이 설계(24 V 입력, 2.0~28.3 V 출력)에 그대로 맞음
- **MODE = DCM + hiccup**(49.9 kΩ to AGND). 경부하 DCM, 중·고부하는 자연스럽게 CCM
- 펌웨어 측 보완은 유지: 기동 전 V_OUT(Seebeck) 측정 → 그 값 이상에서 ramp, INA240 음전류 감지 차단

### 0-2. 모듈 독립 OVP 추가
- LM517x의 OVP는 **FB 전압 기준**(Vref + 7.5~10%)이라, FB 상단 저항이 open되면 FB가 낮게 읽혀 출력이 폭주해도 OVP가 동작하지 않음
- → 모듈에 **V_OUT 전용 분압 + comparator(30 V)**를 따로 두고, trip 시 LM5175 EN/UVLO를 끌어내리고 MOD_OK를 fault로

### 0-3. 모듈 load switch = LM5069-1 (TCO 경로 포함)
- 모듈별 high-side 스위치를 hot-swap controller로 구현. **TCO를 UVLO 분압 상단에 직렬** → TCO 개방 시 UVLO = 0 → gate off(MCU·logic 독립). interlock도 UVLO를 open-drain으로 끌어내림

## 1. 입력 보호 체인

```
입력 커넥터(잠금형, ≥ 15 A) → 퓨즈 15 A time-lag → TVS → CM choke → LM74700 + FET(역접)
 → LM5069-2 + FET(hot-swap·circuit breaker·UVLO/OVLO) → 24 V bus(bulk + π 필터) → 가지 fuse/PTC
```

| 블록 | 부품·값 | 근거 |
|---|---|---|
| 퓨즈 | **15 A time-lag, 32 V DC 이상** | 연속 정격 약 75% × 50 °C derating 0.85~0.9 → 10 A는 약 6.5 A가 한계라 정상 7.1 A에서 피로 개방 위험. 15 A면 약 9.9 A. FET 단락 등 최후 보호, 실제 단락은 breaker가 먼저 차단. **I²t가 LM5069 FET SOA보다 위인지 확인** |
| TVS | 정방향 SMCJ33A급(standoff 33 V, clamp 약 53 V < LM5175 VIN abs 60 V), 역방향 별도 단방향 TVS | LM74700 앱노트도 24 V에 단방향 2개 구성 권장(양방향 1개 부적합) |
| 역접 보호 | **LM74700**(3.2~65 V, 역전압 −65 V, 순방향 20 mV 레귤레이션, 역전류 차단 0.45 µs) + N-FET | FET: **VDS ≥ 75 V**, VGS ≥ 15 V, Vth ≤ 2.5 V, RDS(on) **2.5~6 mΩ @ 4.5 V**(20~50 mV / 7~8 A) |
| EMI | CM choke(≥ 10 A) + bus 측 π(세라믹 + bulk) | 입력측 C는 작게(hot-swap 앞 돌입 방지) |
| Hot-swap | **LM5069-2(auto-retry)**, R_S **5 mΩ** | I_LIM 9.7 / 11.0 / 12.3 A, breaker 16 / 21 / 26 A. 정상 최대 7.1 A(170 W) |
| 전력 제한 | P_LIM **45 W** (V_SNS 하한 근처의 오차 영역 회피, L-3), R_PWR은 datasheet 식으로 산출 | |
| 돌입 시간 | bus 총 용량 약 1000 µF(메인 + 모듈 2) → 45 W에서 약 6.4 ms, P_LIM이 30 W로 치우쳐도 9.6 ms | $t \approx \dfrac{C V^2}{2P}$. **하류 converter(LM5175, LED, buck)는 LM5069 PGD 이후 enable** |
| Fault timer | C_TIMER **470 nF** → 14.7 / 22.1 / 38.3 ms(min/typ/max) | 최소값이 돌입 시간의 1.5배 이상 |
| UVLO | R1 **95.3 kΩ**, R2 **15.4 kΩ** → 해제 20 V / 차단 18 V | 히스테리시스 21 µA × R1 |
| OVLO | R3 **95.3 kΩ**, R4 **8.66 kΩ** → 차단 30 V / 복귀 28 V | 어댑터 이상 전압 |
| Hot-swap FET | VDS ≥ 60 V(100 V 권장), RDS(on) ≤ 5 mΩ, **SOA: 50 W × 40 ms @ Tc 60 °C(derating 후)** | timer 최대값 동안 전력 제한 운전을 견뎌야 함 |

- 메인 입력은 **auto-retry(-2)**: 순간 정전·노이즈 후 사람 없이 복구(재시도 duty 0.5%). 모듈 스위치는 latch(-1)

## 2. TEC 모듈 보호 (모듈 A·B 동일)

| 항목 | 값 | 비고 |
|---|---|---|
| Load switch(메인 보드) | LM5069-1, R_S **5 mΩ** → I_LIM 9.7 / 11.0 / 12.3 A | 모듈 입력 24 V에서 5.5 A, **18 V에서 최대 8.2 A**(v1.3) |
| TCO | hot 블록 bimetal NC **75 °C(±3 °C)**를 **UVLO 상단 직렬**, 배선은 모듈 커넥터 TCO 루프 2핀 | 재접촉 시 자동 재기동 방지: TCO 상태가 latch에 들어가 EN과 UVLO pull-down 유지 |
| 평균 전류 제한 | LM5175 ISNS(출력측) **8 mΩ** → 5.4 / 6.25 / 7.1 A | fallback 4.9 A 이상, MCU loop 실패 시 HW 상한 |
| 독립 OVP | V_OUT 별도 분압 + comparator, **30 V** | FB 경로 고장과 무관 |
| 음전류 | INA240(양방향, 중점 기준) + comparator, 약 −0.2 A | DCM이 1차, 이것은 2차 |
| **과전류** | 같은 INA240 출력 + comparator **6.0 A** (TEC I_max 6.3 A 이하) | ISNS 상한(최대 7.1 A)보다 낮게, MOD_OK로 (L-2) |
| MOD_OK 구성 | (기동 blanking ∨ PGOOD) ∧ ¬OVP ∧ ¬음전류 ∧ ¬과전류 ∧ 모듈 과온 아님 | blanking = EN 후 약 26 ms(REVIEW_017 R-1). load switch PGD는 메인에서 EN_A와 AND(R-7), 메인은 MOD_OK를 자기 EN_A 지연으로 자격 판정 |
| MOD_OK | 모듈이 push-pull로 **high = 정상**, 메인 보드 pull-down | 커넥터 빠짐 = fault |
| EN | 모듈 쪽 10 kΩ 직렬 + 100 kΩ pull-down, active-high | local fault(FLT_N)가 diode로 EN을 끌어내림, 메인 push-pull과 경합 없음(R-2) |

**V_SET 주입 — 전압-전류 sink 방식 (v1.1, L-2)**
- v1의 "DAC 저전압 = 고출력" 주입은 STM32 DAC data register reset 값 0 때문에, 값을 쓰기 전에 DAC를 enable하면 28 V 지령이 나가는 빈틈이 있었음
- 변경: FB 노드에서 **지령 비례 전류를 빼내는** 회로
  - DAC → 분압 10 : 1(90.9 kΩ / 10 kΩ, DAC Hi-Z 시 0 V) → rail-to-rail op-amp → NPN(또는 소신호 NMOS) emitter + $R_e$ **1.24 kΩ** → collector가 FB 노드에서 전류 sink
  - FB 분압 $R_t$ = 100 kΩ, $R_b$ = **66.5 kΩ** → 지령 0일 때 $V_{OUT} \approx 2.0$ V (v1.2)

$$V_{OUT} = 0.8\left(1+\frac{R_t}{R_b}\right) + \frac{V_{DAC}/10}{R_e}\,R_t$$

  - $V_{DAC}$ 0 → 3.3 V에서 $V_{OUT}$ 2.0 → **28.3 V(DAC full scale로도 그 이상 불가)**, 약 6.4 mV/LSB
  - emitter 최대 0.33 V로 collector(FB 0.8 V)와의 여유 약 0.47 V 확보. sink 소자는 FB 핀 가까이, collector 기생 용량 최소
- **DAC 0 V, DAC Hi-Z, op-amp 전원 상실 = 모두 최소 출력**
- 남는 고장(op-amp 출력 고착 high, 트랜지스터 C-E 단락)은 최대 약 28 V → ISNS 전류 제한, **과전류 6.0 A comparator**, 독립 OVP, hot NTC, TCO가 차례로 차단
- 펌웨어 규칙(T8 시험 포함): EN low 상태에서 DAC 값 설정 → DAC enable → V_OUT(Seebeck) 확인 → EN

## 3. Interlock 회로

### 3-1. 전원과 기준
- **interlock 전용 3.3 V**: 24 V에서 직접 60 V 입력 LDO(50 mA급) + 전용 fuse. 5 V buck 고장과 무관
- 기준 전압: 2.5 V shunt reference(0.1%), comparator 임계와 NTC 분압을 같은 기준에 연결(ratiometric)
- 모든 fault 라인은 open-drain wired-AND, pull-up은 interlock 3.3 V → **interlock 전원이 없으면 모든 라인 low = 전부 차단**
- 각 fault 라인에 **약 1 MΩ weak pull-down** 병렬: pull-up 저항이 open되면 라인이 floating 대신 fault로 감 (L-4)

### 3-2. 검출 회로

**NTC window comparator** (10 kΩ, B = 3950, 기준 2.5 V)

| 채널 | Pull-up | trip | 기울기 | 고장 판정 |
|---|---|---|---|---|
| hot 블록 A·B 과온 | **1.76 kΩ (= R@70 °C)** | **70 °C** (1.25 V) | −21.0 mV/K | open 판정 임계 **2.48 V**: open(2.50 V)과 −20 °C 판독(2.459 V) 양쪽에 약 20 mV 여유(기준 0.1%·저항 1%·offset 합 약 ±5 mV의 4배) / short → 0 V는 과온과 같은 방향 trip |
| glycol 결빙 | 30.3 kΩ (= R@2 °C) | 2 °C (1.25 V) | −32.6 mV/K | open → 결빙과 같은 방향 trip / short → 95 °C 상당 0.065 V 이하이면 trip |

- **trip 상향 근거 (L-1)**: 40 °C fallback에서 hot면 열량 약 168 W × $R_h$(1 string) 0.131 K/W → $T_h$ ≈ 62 °C. 65 °C trip은 여유 3 K로 nuisance trip 위험 → **전기 trip 70 °C, TCO 75 °C**(HP 계열 최대 운전 온도 80 °C, hot면은 블록보다 약 2.5 K 높음). T6에서 실제 $T_h$ 측정
- 노드마다 RC filter(약 1 ms), NTC 배선은 TEC 모듈 배선과 분리·twisted pair
- **1 MΩ to 3.3 V bias(L-5 제안) 미채택**: open 시 노드 상승이 1.4 mV(R_p 1.76 kΩ) / 23 mV(R_p 30 kΩ)에 그쳐 판정 여유를 실질적으로 늘리지 못함. 대신 MCU ADC로 같은 NTC를 별도 모니터링해 개연성 판정(경보용), 겨울 TEC 정지 중 open 판정 경보는 펌웨어가 억제
- hysteresis 약 2 K

**Missing-pulse 검출 (hot loop)**
- 유량 센서는 **1 L/min에서 10 Hz 이상** 내는 hall 형으로 선정. open-collector → pull-up + RC + Schmitt
- 74LVC1G123급 재트리거 monostable, $\tau = 1/f_{trip}$, trip 기준 1.0 L/min(설계 1.5 L/min)
  - 예: 23 Hz/(L/min) 센서 → τ ≈ 43 ms, 검출 ≤ 약 90 ms / 11 Hz 센서 → τ ≈ 91 ms, 검출 ≤ 약 180 ms (RC ±20% 포함해도 1 s 요구 충족)
- hot pump tach도 같은 회로 1개 추가. **유량 상실 OR tach 상실 = fault**
- 기동 시: pump를 먼저 돌리고 유량이 확인된 뒤에만 MCU가 latch reset을 요청(그 전까지 power-on trip 유지)

**그 밖의 검출**
- 본딩 전류: 코일 본딩선 ↔ GND 사이 100 Ω shunt + 증폭 + window comparator(±1 mA)
- 누수·tray 넘침: 전극형, 고저항 pull-up(µA급, 전기분해 최소)
- watchdog: STM32 감시용 window watchdog 내장 supervisor(후보 TPS3850급) → global fault. **펌웨어 갱신 모드**에서는 SET 핀으로 timeout 연장 또는 비활성(그동안 TEC·heater는 latch로 차단 유지), closed window가 부팅 시간보다 짧은지 확인 (L-6)

### 3-3. Fault 경로 표

| 입력 | EN_A | EN_B | HEATER_EN | PUMP_OK |
|---|---|---|---|---|
| hot loop 유량 상실 또는 tach 상실 | ● | ● | | |
| hot NTC A / B (window) | A | B | | |
| glycol 결빙 (window) | ● | ● | | |
| TCO A / B | A | B | | |
| cold 블록 밸브 A / B 닫힘·불일치 | A | B | | |
| MOD_OK A / B (PGOOD, 독립 OVP, 음전류, 모듈 NTC, PRESENT) | A | B | | |
| watchdog 만료 | ● | ● | ● | |
| 탱크 수위 저하, 양액 유량 상실, heater NTC(window), 본딩 전류 > 1 mA | | | ● | |
| 누수(냉수 구역·bay), tray 넘침 | ● | ● | ● | ● |
| 메인 LM5069 UV/OV/fault | ● | ● | ● | ● |
| 모듈 load switch fault (→ MOD_OK) | A | B | | |
| 양액 본딩 전류 > ±1 mA, 본딩선 연속성 상실, self-test 실패 | | | ● | |
| glycol loop 누설 > ±1 mA (TEC 단자 누설, DETAIL_03 §1-5) | 펌웨어 경보·출력 제한 | 〃 | | |
| interlock 전원 상실 | ● | ● | ● | ● |

### 3-4. Latch와 출력
- 출력마다 **D flip-flop(74LVC1G74급)**: D = 1, **PRE\_n은 3.3 V 직결**(floating 시 Q 고정 방지), CLK = 자격 판정된 RESET_REQ(또는 수동 버튼), **CLR\_n = 해당 fault 라인(wired-AND)**
  - RESET_REQ 자격 판정: **≥ 1 ms RC + Schmitt**, MCU는 5 ms 이상 유지해야 reset 성립 → 전원 투입 중 MCU 핀 글리치로 latch가 풀리지 않음
  - fault가 있는 동안은 CLR이 걸려 reset 요청이 무시됨
  - power-on: interlock 3.3 V supervisor 출력이 모든 CLR\_n에 들어가 **전원 투입 = trip**
- 출력 gating: $EN = Q \wedge \overline{FAULT}$ (74LVC1G08) — FF가 high로 고착돼도 fault 순간 차단
- EN_A → 모듈 A LM5175 EN(모듈 pull-down) **그리고** 반전 open-drain으로 모듈 A load switch UVLO pull-down → 차단 시 driver 정지 + 모듈 무전원
- HEATER_EN → heater relay coil driver와 FET gate AND 입력(MCU 지령과 AND). relay는 high-side NO, 온도 퓨즈 직렬
- PUMP_OK → pump PWM driver enable
- **interlock 전원 상실 시**: LM5175 EN(모듈 pull-down)은 차단되지만 모듈 load switch의 UVLO pull-down은 풀려 모듈 입력에는 24 V가 들어감 — driver가 정지해 있으므로 위험 없음 (L-4, 의도된 동작으로 명시)
- 과온 trip reset 횟수 제한(시간당 3회)은 펌웨어 정책. 하드웨어는 "fault가 없을 때만 reset 가능"만 보장

## 4. 남은 확인 항목
0. HP-127-1.4-1.5-74(P) 개별 datasheet로 최대 운전 온도 80 °C 최종 확인
1. LM5175: buck-boost 영역 DCM 동작, 최소 on-time(24 → 2.0 V), SYNC 상실 시 RT 복귀, EN·UVLO 임계, ISNS 공통모드(출력측 28 V), MODE 핀 읽는 시점
2. LM5069: R_PWR 식·P_LIM 정확도 곡선, timer 전류, UVLO 21 µA sink·OVLO source 방향, -1 latch의 UVLO toggle 해제, GATE pull-down, PGD 임계 / FET SOA 곡선 대조
2-1. LM74700: 실제 charge pump 구동 전압 기준 RDS(on)
2-2. 74LVC1G123 외부 R/C 최소값·재트리거 정확도, TPS3850 SET 핀 timeout 옵션
3. 유량 센서 모델(펄스 상수, 316SS 또는 PP 재질 — hot loop는 Cu/황동 계열 loop이므로 황동 몸체 가능)
4. supervisor·watchdog·comparator 구체 품번
5. T7(보호 응답) 시험 항목에 위 경로별 응답 시간·전원 투입 trip·커넥터 반삽입 시험 추가
