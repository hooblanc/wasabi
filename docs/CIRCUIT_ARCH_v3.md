# 회로 아키텍처 v3.8 (CIRCUIT_ARCH_v3) — 2026-12-12

v3.8: REVIEW_018 — TEC 모듈 커넥터를 **전원 Mini-Fit Jr 2×2 + 신호 keyed box header 2×8**로 분리, PRESENT last-mate 요구 삭제(정비 모드 LS 무전원 절차로 대체), REF_OUT 추가(메인 ADC 차동 측정), 상태선 정리(MOD_OK·PRESENT·LS PGD)

v3.7: REVIEW_017 — 구버전 값 정리(출력 2.0~28.3 V, 200 kHz, 2차 LC 삭제, TCO 75 °C·LM5069-1 UVLO 직렬), 입력 퓨즈 15 A T + 커넥터 ≥ 15 A, TEC 모듈 커넥터 2×10(VIN·PGND 각 4핀, 8.2 A 연속), 24 V 직결 부품 ≥ 60 V 규칙, MOD_OK blanking·EN 직렬 저항·AGND_S 직렬 저항·BIAS 게이팅. TEC 모듈 회로도 rev A: `hw/tec_module/`

v3.6: REVIEW_016 — 절연 소자 1차측 5 V, 침지 코일 절연 이음·양액 본딩 2선 + self-test, glycol loop 누설 감시 채널

v3.5: 센서 AFE·접지 상세(CIRCUIT_DETAIL_03) — EC 영역 절연 전원을 ISO1640 + 1 W DC-DC로, pH/ORP/DO는 ADM3260, 제어 수온은 MAX31865 + PT1000, 센서 I²C는 TCA9548A mux, 접지 GND 6분할 + star. 블록 다이어그램 v6(5장, 신호선·전원 흐름 포함)

v3.4: REVIEW_015 반영 — 모듈 load switch 5 mΩ, BIAS용 12 V를 TEC 모듈 커넥터에 추가, EZO 링크 표기 I²C로 통일

v3.3: TEC 모듈 상세(CIRCUIT_DETAIL_02) — 2차 LC 필터 삭제(ripple 0.2~0.5%), V_SET 최소 2.0 V, TCO 75 °C, potted TEC, 바깥 전류 loop 대역 ≤ 50 Hz

v3.2: TEC driver **LM5176 → LM5175**(DCM/diode emulation 선택 가능, CIRCUIT_DETAIL_01 §0), 모듈 독립 OVP·LM5069-1 load switch, MCU 분할·통신 선정 근거(§6-1) 추가

v3.1: REVIEW_013(K-1~K-6) 반영 — TEC 모듈 커넥터 정의·모듈별 load switch, 화학 센서 4영역 절연, TCO를 load switch gate에 직렬·latch 입력, 단일 보드 규칙(예비 보드·귀환 경로·creepage·interlock 전원), I/O 예산표, 카메라 24 V 급전

기준: DESIGN_BASELINE v2.0 (REVIEW_011 보완 포함). REVIEW_012(J-1~J-7) 반영.
**v3 변경 (사용자 결정)**: 보드 구성을 **메인 보드 1장 + TEC driver 모듈 2개(string당 1개, 호환·예비 1개) + 카메라**로 변경. 화학 센서 1차 = Atlas EZO + 절연(메인 보드의 절연 구역). 블록 다이어그램: `drawings/wasabi_block_diagram_v6.pdf` (bd_v6_p1~p5)
목적: 회로 상세 설계 전에 **보드 분할, power tree, 보호 체계, 센서·접지 전략**을 고정. IC 이름은 후보이며 datasheet 확인 후 확정한다(특히 LM5175 DCM 모드 지원 여부, J-2).

v1 대비 변경: TEC 2차 차단 경로(bimetal) + fail-safe 극성 + 유량 기반 interlock + OVP + latch 정책(J-1), LM5175 역전류·FB 주입 극성·필터·open 판정(J-2), 분기 밸브 modulating 형(J-3), heater high-side 차단·본딩 전류 trip·TEC 누설 대책(J-4), STM32 백업 PI·RTC supercap·bootloader 경로(J-5), AFE 위치·RS-485 링크(J-6), 3.3 V 분리·가지별 fuse·EMI·interleave(J-7).

## 1. 보드 구성 (v3)

| 보드 | 위치 | 내용 |
|---|---|---|
| **메인 보드** (4층, conformal coating) | bay 안 칸막이 쪽 중간 높이, drip shield 아래 | **전력 구역**: 입력단(역접·TVS·EMI·hot-swap), 24 V bus, 12 V / 5 V / 3.3 V, heater·LED·pump·fan·밸브 driver, TEC 모듈 커넥터 ×2 / **제어 구역**: STM32G4, ESP32, RTC + supercap, 수온 RTD AFE / **interlock 구역**: 이산 logic, latch, window watchdog, 본딩 전류 감시 / **절연 센서 구역**: **EC / pH / ORP / DO 4영역**(같은 양액의 기준 전극끼리 공통 기준 금지, K-2) 각각 절연 DC-DC + 절연 I²C(EZO I²C 모드) + EZO 소켓, 탐침 커넥터는 보드 가장자리 |
| **TEC driver 모듈 A / B** | 메인 보드에 꽂음(board-to-board) | LM5175 + FET + 인덕터 + INA240 + 독립 OVP·OC·음전류·과온 comparator + 모듈 3.3 V LDO. 두 모듈 호환, 예비 1개. bench 단독 시험(T8) 가능 |
| **카메라** | 상부 cap | Pi Zero 2 W + Camera Module 3 Wide, 녹색 보조 LED. **24 V 급전 + 현지 5 V buck**(약 70 cm 케이블 전압 강하 회피) |
| **예비** | — | **실장 완료 예비 메인 보드 1장 + TEC 모듈 1개** (단일 보드 SPOF 대응, K-4) |

- **구역 배치 규칙**: 전력 구역(SW node·인덕터·TEC 모듈 커넥터)과 절연 센서 구역은 보드 반대편 모서리. 절연 영역 둘레 slot(creepage), 각 영역 기준은 분리
- 탐침 케이블 약 30~50 cm, 칸막이 gland 관통, 차폐는 AFE 쪽 한 점 접지
- STM32G4 ↔ ESP32: 같은 보드 **UART + CRC**. EZO ↔ ESP32: 보드 안 **절연 I²C ×4**(EZO I²C 모드, ESP32 UART 수 부족 회피). 외기 SHT45는 케이블 1 m 이상이면 differential I²C(PCA9615 등)
- **구역 규칙 (K-4)**: TEC 모듈 커넥터는 입력단 바로 옆. 모듈이 입력 bulk·세라믹 커패시터를 자체 보유해 메인 보드에는 DC만 흐르게 함. 대전류 귀환이 제어·절연 구역 아래를 지나지 않음. 절연 slot 아래는 **모든 층 동박 제거**, creepage **≥ 2.5 mm**(기능 절연)
- **interlock 전원**: 전용 LDO + fuse로 분리. **interlock 전원 상실 = EN·relay 차단**(규칙으로 명문화)

**TEC 모듈 커넥터 (K-1)**

| 신호 | 방향 | 비고 |
|---|---|---|
| **전원 커넥터 Mini-Fit Jr 2×2** (24 V ×2, GND ×2, 9 A/핀, 잠금·극성) | 메인 → 모듈 | **연속 8.2 A**(18 V 입력·28 V/5 A), **단시간 12.3 A**(LS I_LIM 최대) |
| **신호 커넥터 keyed box header 2×8** | — | 12 V, AGND_S, SYNC, EN, V_SET, I_SNS_OUT, **REF_OUT**, V_OUT_MON, MOD_NTC_OUT, MOD_OK, PRESENT, TCO ×2, GND ×3. 메인 ADC 입력은 모두 ≤ 2.4 V(VREFBUF 2.5 V) |
| AGND sense (Kelvin) | — | V_SET·I_SNS·V_OUT 기준. **메인 쪽은 ADC 차동 기준으로만 사용, 메인 GND에 묶지 않음.** 모듈 쪽 10 Ω 직렬 (REVIEW_017 R-3) |
| EN | 메인 → 모듈 | **모듈 쪽 10 kΩ 직렬 + 100 kΩ pull-down**, active-high(local fault가 우선, R-2) |
| V_SET | 메인 → 모듈 | **모듈 쪽 기본값 = 최소 출력** (커넥터 빠짐·반삽입 시 최소) |
| I_SNS (차동 또는 AGND 기준) | 모듈 → 메인 | INA240 출력, 양·음전류 |
| **V_OUT 모니터** | 모듈 → 메인 | open string 판정, Seebeck pre-bias 측정 후 ramp |
| SYNC | 메인 → 모듈 | 180° interleave |
| **12 V (BIAS)** | 메인 → 모듈 | LM5175 BIAS 공급. 모듈 VIN이 있을 때만 모듈 안 P-FET로 인가(R-4) |
| MOD_OK | 모듈 → 메인 | push-pull high = 정상. = OVP·OC·음전류·과온 없음 ∧ (기동 blanking 약 26 ms ∨ PGOOD). 메인은 자기 EN_A 지연 신호로 자격 판정(모듈 무전원 = low, R-1) |
| **모듈 NTC** | 모듈 → 메인 | FET·인덕터 derating |
| **PRESENT** | 모듈 → 메인 | 모듈 쪽 PGND loop, 메인 pull-up. last-mate는 구현하지 않음 — 모듈 착탈은 정비 모드(LS 무전원)에서만 |
| TCO 루프 (2핀) | — | hot 블록 bimetal 75 °C를 **모듈 LM5069-1 UVLO 분압 상단에 직렬**(TEC 출력 커넥터 → 모듈 → 메인) |

- 커넥터는 **keyed**(역삽입 방지). TEC 출력은 모듈의 별도 잠금형 커넥터(≥ 6 A)
- **모듈별 high-side load switch**(메인 보드, 돌입 제한 + 전류 제한): 정비 모드에서 해당 모듈을 무전원으로 만든 뒤 교체(핫플러그 금지 원칙 + 실수 대비)
- LM5176은 CCM 전용으로 확인되어 **LM5175(MODE = DCM + hiccup)로 변경**. pre-bias ramp + 음전류 차단은 2차 대책으로 유지, T8에서 역전류 시험
- 보드 간·외부 케이블은 모두 잠금형 커넥터

## 2. Power tree v6.1

| 레일 | 공급원 | 부하 | 정상 최대 | 최악 | 비고 |
|---|---|---|---|---|---|
| 24 V 입력 | 외부 어댑터 24 V 240 W(40 °C derating 확인) | 전체 | 160 W | 170 W(40 °C fallback, 분기 밸브 유지 전력 포함) | |
| 입력단 | 역접 보호(ideal diode), TVS, **CM choke + π filter**, hot-swap + circuit breaker | 24 V bus | 7 A | 8 A + 돌입 | 후보 LM74700, LM5069 + 외부 FET |
| TEC A / B | LM5175 ×2, **SYNC 200 kHz 180° interleave**, **2.0~28.3 V**(출력단 정격 ≥ 35 V → 50 V 부품), **독립 OVP 30 V** | TEC 2S string | 2.96 A / 16.9 V (string당) | 4.90 A / 25.6 V (1 string), 입력 24 V에서 5.5 A·18 V에서 7.3 A | INA240, 모듈 LS |
| Heater | **high-side relay + low-side FET**(OFF 시 발열체 양단 무전위) | 40 W | 겨울 전용 | 1.7 A | 온도 퓨즈 직렬 |
| LED | buck CC 4채널 | 최대 26 W | 17 W | 26 W | string Vf < 약 21 V(buck headroom), cap 과온 derating |
| 24 V 직결 | PWM low-side + tach | pump 3(D5), coil fan 2 | 13 W | 17 W + 돌입 | 채널별 soft-start, 순차 기동, 가지 PTC |
| 24 V 차단 밸브 ×2 | H-bridge + end-switch | 전동 볼밸브(on/off) | 0 W | 동작 중 각 2~5 W | 순차 구동, 월 1회 시험 |
| 24 V 분기 밸브 ×2 | **0~10 V(또는 2~10 V) modulating actuator + 위치 feedback** | glycol 분기(공기 coil, 침지 코일) | 2~6 W(유지) | 동작 중 각 5 W | 대안: floating 3-point + potentiometer |
| 12 V buck | 24 → 12 V, 2 A | radiator fan 3, air pump, 순환·배기 fan, damper | 8 W | 12 W | |
| 5 V buck | 24 → 5 V, 2 A | 김서림 heater, 3.3 V 레일 입력, **절연 소자 1차측 ×4** | 3.5 W | 6 W | 카메라는 24 V로 급전(cap에서 buck) |
| 카메라 | 24 V → cap 현지 5 V buck | Pi Zero 2 W + 카메라 | 2.5 W | 4 W | |
| 3.3 V digital | 5 V → 3.3 V buck, **1 A** | ESP32(피크 약 500 mA), STM32G4, logic | 1 W | 2 W | |
| 3.3 V analog | 별도 LDO | RTD AFE, comparator 기준 전압 | 0.1 W | 0.2 W | digital과 분리 |
| 절연 ×4 | **1차측 5 V**: ADM3260 ×3 (pH/ORP/DO), ISO1640 + 1 W DC-DC (EC) | EC / pH / ORP / DO | 1차측 합 약 1~1.5 W | 약 2 W | 효율 낮음, 5 V 예산에 포함 |
| interlock 전용 | 3.3 V LDO + fuse | interlock logic | 0.1 W | 0.2 W | 상실 시 차단 쪽 |

- MISC 합계는 분기 밸브 유지 전력(2~6 W)만큼 늘어남 → 기준 문서의 기타 28 W를 **약 32 W**로 재산정 필요(40 °C fallback 약 170 W, 200 W 상한 이내)
- 모든 가지에 fuse 또는 PTC(배선 소선 보호)
- **24 V bus 직결 소자 입력 정격 ≥ 60 V** (입력 TVS clamp 약 53 V, REVIEW_017 S-7): 12 V·5 V buck, LED buck, pump·밸브 driver FET, 카메라 현지 buck, 모듈 LDO, interlock LDO, bus 커패시터. LM5175는 VIN abs 60 V
- **bus < 21 V**: TEC 출력 상한 축소(140 W)와 함께 LED buck headroom 부족으로 감광됨 — 같은 방향의 정책으로 허용 (S-6)
- 입력 hot-swap 정격은 정상 7 A + 돌입 기준, pump 3대 순차 기동

## 3. TEC driver 설계 포인트
1. **구조**: LM5175 CV 운전(내부 crossover 약 4 kHz), 바깥 전류 loop는 STM32G4 + INA240, **샘플링 1 kHz·loop 대역 ≤ 50 Hz**. LM5175 평균 전류 제한 = MCU 독립 HW 과전류 보호
2. **FB 주입 극성 (fail-safe)**: divider 기본값이 **출력 최소**가 되게 구성하고, DAC는 출력을 **올리는** 방향으로 주입. STM32 reset으로 DAC가 Hi-Z가 되면 출력은 최소로 감
3. **OVP 약 30 V**: FB 저항 open 등으로 출력이 폭주해도 TEC 2S Vmax(약 33 V) 이하에서 정지
4. **Seebeck pre-bias·역전류 (J-2)**: 동기식 4-switch를 FPWM으로 운전하면 전류 sink가 가능해, 정지 직후 Seebeck 약 4 V가 걸린 상태에서 설정값이 그보다 낮으면 **TEC에 역전류가 흘러 cold면을 가열**하고 입력으로 역급전함
   - 저부하는 DCM(diode emulation) 운전 — LM5175 MODE 핀으로 확인됨(DETAIL_01 §0-1)
   - 기동 시 출력 전압을 먼저 측정해 그 값부터 ramp
   - INA240 음전류 감지 → 해당 string 차단
5. **출력 필터**: 2차 LC 필터 삭제(출력 커패시터만으로 ripple 0.2~0.5%, DETAIL_02 §4). 커넥터 쪽 ferrite + 1 µF(DNP 옵션)만
6. **f_sw 200 kHz**(STM32 SYNC, RT는 약 175 kHz), 두 driver는 180° interleave
7. **open string 판정**: 전압 상승 + 전류 약 0 → open 경보, 해당 cold 블록 밸브 닫는 시퀀스로 연결
8. **격리 밸브 interlock**: 밸브 end-switch "닫힘" 또는 위치 불일치 → 해당 string EN 차단
9. string staging: 25 W 미만은 1 string 운전, 매일 교대

## 4. 보호·interlock 체계 (MCU 독립, 이중 경로)

**1차 경로: 이산 logic → LM5175 EN / heater gate·relay**

| 입력 | 검출 회로 | 동작 |
|---|---|---|
| **hot loop 유량 상실** | **유량 pulse** 재트리거 monostable(missing pulse) → comparator. pump tach는 보조로 OR | TEC A/B EN 차단 ≤ 1 s |
| hot side 과온 | NTC + comparator(hysteresis), **open·short 모두 trip 쪽으로 판정되는 divider** | TEC EN 차단 |
| TEC 과전류·음전류 | LM5175 전류 제한, INA240 alert(window) | 해당 string 차단 |
| glycol 결빙(≤ 2 °C) | NTC + comparator(fail-safe divider) | TEC EN 차단 |
| cold 블록 밸브 닫힘·불일치 | end-switch(MCU·HW 양쪽 입력) | 해당 string EN 차단 + 경보 |
| heater: 수위·유량·과온 | float, 유량 pulse, NTC + comparator, 온도 퓨즈 | FET gate 차단 + high-side relay 개방 |
| **코일 본딩 전류 > 약 1 mA** | shunt + 증폭 + comparator | **heater 차단**(GFCI 역할) + 경보 |
| 누수(냉수 구역·bay), tray 넘침 | 전극형 → comparator | heater 차단, pump 정지, 경보 |
| STM32G4 hang | 외부 window watchdog | TEC·heater 차단 |
| **TCO 개방**(hot 블록 75 °C) | TCO 상태선(open = fault) | 해당 string latch trip (K-3) |
| TEC 모듈 MOD_OK low(EN_A 지연 후) / PRESENT 이상 / 모듈 LS PGD low | 상태선 | 해당 string 차단 |
| interlock 전원 상실 | 설계 규칙(pull-down·NC relay) | EN·relay 모두 차단 |

**2차 경로: 수동 소자, 전원·logic·MCU 모두와 독립**
- hot 블록마다 **bimetal thermal cutoff(NC, 75 °C ±3, KSD301급)** → **모듈별 load switch(LM5069-1) UVLO 분압 상단에 직렬**(소전류, DC 5 A 차단 정격 문제 회피, K-3). UVLO 핀 100 nF + twisted pair(R-5). 자동 복귀형이어도 TCO 상태가 latch에 들어가 재기동 반복 없음. 수동 복귀형 사용도 가능
- heater: 온도 퓨즈(비복귀) 직렬

**fail-safe 규칙**
- EN은 **pull-down 기본 + active-high**: 배선 단선·커넥터 빠짐 = 차단
- latch는 **전원 투입 시 tripped 상태로 시작**, MCU self-test 후 해제
- 과온 trip 자동 reset은 **시간당 3회** 제한, 초과 시 수동 reset
- 펌웨어는 상태 읽기와 reset 요청만

## 5. 센서와 양액 접지
**양액에 닿는 금속·전극**: 316SS 침지 코일(양끝 절연 이음으로 glycol loop와 전기적으로 분리, DETAIL_03 §1-3), heater 피복, pump(마그네틱 구동), EC·pH·ORP·DO 탐침, 수온 RTD 피복

1. **화학 센서는 4영역 개별 절연**(EC / pH / ORP / DO). 같은 양액에 담긴 기준 전극끼리 공통 기준 금지 (K-2)
2. **양액 기준 전위**: 침지 코일을 시스템 GND에 한 점 본딩. 본딩선 전류 감시 = 누설·전식 감시 + heater interlock(>1 mA)
3. **heater OFF 시 무전위**: high-side relay로 OFF 상태에서 발열체가 +24 V에 걸리지 않게 함
4. **TEC 단자 누설**: 단열 함 결로 시 TEC 단자(0~28 V) → GND 본딩된 Cu 블록 누설 가능 → **둘레 밀봉형 TEC**, lead 실리콘 마감, 함 기밀 + 흡습제
5. 탐침 입력 ESD TVS(보충 시 사람이 양액을 만짐), 탐침 케이블 차폐는 AFE 쪽 한 점 접지
6. T12 soak에서 TEC 0 / 50 / 100% 출력별 판독 변동, 본딩 전류로 검증

| 센서 | 인터페이스 | 연결 |
|---|---|---|
| EC, pH, ORP, DO | 절연 I²C ×4 (EZO I²C 모드) | 메인 보드 절연 구역 → ESP32 |
| **제어용 수온 RTD(PT1000)** | ratiometric ADC | **STM32 직결**(백업 PI loop용) |
| glycol 공급·복귀, hot loop 온도 | RTD 또는 NTC | 메인 보드 제어 구역 / interlock용 NTC는 interlock 구역 |
| 공기 온습도(챔버, 외기, bay) | SHT45 I²C(짧은 케이블, 외기는 버퍼 검토) | 메인 보드 → ESP32 |
| CO₂ | SCD41 I²C | 메인 보드 → ESP32 |
| 유량(양액, glycol, hot loop) | pulse | hot loop는 interlock에도 |
| 수위·누수·밸브 위치 | digital / 전극 / end-switch / 0~10 V feedback | |

## 5-1. 센서 전체 목록과 I/O 예산 (K-5)

**추가 센서** (기준 문서 §10 일치): 잎 IR 온도(MLX90614급, I²C), 분광(AS7341급, I²C), **탱크 load cell**(HX711급), 문 열림(reed), 화분 온도, 입력 V/I(power budget), LED·cap NTC, damper 위치

| MCU | 자원 | 사용 | 개수 |
|---|---|---|---|
| STM32G4 | ADC | I_SNS ×2, V_OUT ×2, 모듈 NTC ×2, 제어 수온 PT1000, glycol 공급·복귀, hot loop 온도, heater NTC, LED·cap NTC, 입력 V·I, 본딩 전류, 분기 밸브 위치 ×2 | 18 |
| STM32G4 | DAC | V_SET ×2 (분기 밸브 0~10 V는 PWM + 필터 + 증폭) | 2 |
| STM32G4 | 타이머 capture | pump tach 3, coil fan tach 2, radiator fan tach 3, 유량 3 | 11 |
| STM32G4 | PWM 출력 | pump 3, coil fan 2, radiator fan 3, LED dimming 4, heater 1, 순환·배기 fan 2, air pump 1, 분기 밸브 2 | 18 |
| STM32G4 | GPIO | 차단 밸브 H-bridge 4, end-switch 4, interlock 상태·reset 약 10, 모듈 MOD_OK ×2·PRESENT ×2·LS PGD ×2, float 2, 누수 2, tray 수위 1, 문 열림 1, damper 위치 1 | 약 33 |
| ESP32 | I²C | SHT45 ×3(외기는 differential), SCD41, 잎 IR, 분광, 화분 온도, EZO ×4(절연), load cell(HX711은 2선 GPIO) | 2 bus |
| ESP32 | UART | STM32 (+ STM32 bootloader 제어선 BOOT0·NRST) | 1 |
| ESP32 | GPIO | 카메라 촬영 동기, HX711 | 3 |

- STM32G4는 **G474 급(100핀 이상 패키지)**을 전제로 함. 핀 배정 단계에서 ADC 인스턴스·타이머 채널 충돌 확인
- ESP32는 I/O 여유가 많지 않으므로 GPIO 확장이 필요하면 I²C expander 사용

## 6. MCU 역할과 통신
- **STM32G4**: TEC 전류 loop 2채널, heater, pump·fan PWM·tach, 밸브, interlock 상태·reset, **백업 수온 PI loop**(ESP32 상실 시 수온 RTD로 단독 운전, 공기 측은 안전 기본값), RTC 보유
- **ESP32**: 온도·습도 cascade 제어, 외기 feedforward, 운전 정책, power budget, MQTT, OTA
- **ESP32 상실 시**: STM32가 heartbeat 상실 감지 → 백업 PI로 수온 유지, 광주기는 RTC로 유지
- **RTC backup은 supercap**(배터리 사용 안 함 — 사용자 결정)
- **펌웨어 갱신**: ESP32 OTA → UART로 STM32 bootloader 갱신 경로(BOOT0·NRST 제어선 포함)
- Pi Zero 2 W: Wi-Fi로 홈서버 직접, 촬영 동기는 GPIO 또는 MQTT

## 6-1. MCU 분할·통신 선정 근거
- **두 MCU를 쓰는 이유**: ① 아날로그·timer 자원(ADC 18, DAC 2, capture 11, PWM 18, PWM 동기 샘플링) — ESP32 ADC는 비선형·잡음이 크고 Wi-Fi 사용 중 ADC2 사용 불가, DAC 부족 ② 고장 격리 — Wi-Fi/TLS/OTA 스택 hang·brownout이 TEC 전류 loop에 영향을 주지 않게 ③ 갱신 빈도 분리 — 정책은 ESP32 OTA, 전력단 펌웨어는 고정. 안전 차단은 HW interlock이 맡으므로 두 칩 분할의 근거는 안전보다 ①②③
- **STM32↔ESP32 = UART 1 Mbps + COBS + CRC16 + sequence + heartbeat**: 같은 보드 5 cm 이내, 전이중으로 양쪽이 아무 때나 송신, STM32 system bootloader가 USART 지원 → ESP32가 BOOT0·NRST로 STM32 펌웨어 갱신. SPI는 slave가 먼저 송신 불가(IRQ선 필요), I²C는 느리고 lock-up 위험, CAN은 같은 보드에서 이점이 없고 **ESP32 TWAI는 classic CAN 2.0(FD 미지원)**
- **EZO ↔ ESP32 = 절연 I²C ×4**: ESP32 UART 3개 중 UART0(콘솔)·STM32용을 빼면 부족. I²C는 주소로 4개 공유, 측정 주기 약 1 s라 대역 충분, 보드 안 짧은 배선
- RS-485는 v2(AFE 별도 보드)에서 보드 간 케이블(GND 전위차·잡음)용이었고, 단일 보드로 바뀌며 삭제. 센서 보드를 다시 분리하면 재도입

## 7. 열·기구·EMC
- 메인 보드 주위 최대 약 50~55 °C 가정. 전해 커패시터 105 °C 장수명, 세라믹 우선
- LM5175 FET·인덕터는 동박 방열 + bay 기류, 40 °C fallback 점에서 온도 상승 확인
- 입력 CM choke·π filter, LM5175 interleave, SW node 면적 최소화, 절연 센서 구역과 보드 반대편 배치
- drip shield 아래, 커넥터는 아래를 향하지 않게

## 8. 결정 현황
1. 화학 센서 AFE: **1차 Atlas EZO + 절연(메인 보드 절연 구역), 2차 자체 AFE** — 확정
2. 보드 구성: **메인 보드 1장 + TEC driver 모듈 2개 + 카메라** — 확정 (사용자, 2026-12-11)
3. 통신: **STM32↔ESP32 UART + CRC, EZO 절연 I²C ×4** — 확정
4. 상세 순서: ① 입력 보호 + interlock(이중 경로) ② TEC driver(LM5175, DCM·OVP·FB 극성) ③ 센서 AFE·접지 ④ 나머지 driver ⑤ 회로도·PCB 배치
