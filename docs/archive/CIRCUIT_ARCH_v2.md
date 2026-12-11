# 회로 아키텍처 v2 (CIRCUIT_ARCH_v2) — 2026-12-11

기준: DESIGN_BASELINE v2.0 (REVIEW_011 보완 포함). REVIEW_012(J-1~J-7) 반영.
목적: 회로 상세 설계 전에 **보드 분할, power tree, 보호 체계, 센서·접지 전략**을 고정. IC 이름은 후보이며 datasheet 확인 후 확정한다(특히 LM5176 DCM 모드 지원 여부, J-2).

v1 대비 변경: TEC 2차 차단 경로(bimetal) + fail-safe 극성 + 유량 기반 interlock + OVP + latch 정책(J-1), LM5176 역전류·FB 주입 극성·필터·open 판정(J-2), 분기 밸브 modulating 형(J-3), heater high-side 차단·본딩 전류 trip·TEC 누설 대책(J-4), STM32 백업 PI·RTC supercap·bootloader 경로(J-5), AFE 위치·RS-485 링크(J-6), 3.3 V 분리·가지별 fuse·EMI·interleave(J-7).

## 1. 보드 분할

| 보드 | 위치 | 내용 |
|---|---|---|
| **전력 보드** | bay 상단, drip shield 아래 | 24 V 입력 보호·hot-swap·EMI 필터, TEC driver A/B(LM5176 ×2, 180° interleave), heater driver, LED CC 4채널, pump 3·fan·밸브·damper driver, 12 V / 5 V buck, **HW interlock 로직** |
| **제어 보드** | 전력 보드에 적층 | STM32G4, ESP32, 외부 watchdog, RTC(supercap backup), **제어용 수온 RTD AFE(STM32 직결)**, 디버그 포트 |
| **센서 AFE 보드** | **칸막이의 bay 쪽(건조측)**, 탐침은 gland로 냉수 구역 관통 | 절연 EC / pH·ORP / DO(1차: Atlas EZO + 절연 carrier), 탐침 입력 ESD TVS, **conformal coating** |
| **카메라** | 상부 cap | Pi Zero 2 W + Camera Module 3 Wide, 녹색 보조 LED |

- 제어 보드 ↔ AFE 보드: **절연 UART를 RS-485로**(절연 소자는 AFE 보드 위). 보드 간 I²C 금지
- STM32G4 ↔ ESP32: 같은 보드 안 **UART + CRC**
- 보드 간 케이블은 모두 잠금형 커넥터

## 2. Power tree v6.1

| 레일 | 공급원 | 부하 | 정상 최대 | 최악 | 비고 |
|---|---|---|---|---|---|
| 24 V 입력 | 외부 어댑터 24 V 240 W(40 °C derating 확인) | 전체 | 156 W | 166 W(40 °C fallback) | |
| 입력단 | 역접 보호(ideal diode), TVS, **CM choke + π filter**, hot-swap + circuit breaker | 24 V bus | 7 A | 8 A + 돌입 | 후보 LM74700, LM5069 + 외부 FET |
| TEC A / B | LM5176 ×2, **SYNC 180° interleave**, 0.8~28 V(출력단 정격 ≥ 35 V), **OVP 약 30 V** | TEC 2S string | 2.96 A / 16.9 V (string당) | 4.90 A / 25.6 V (1 string), 입력 약 5.5 A | INA240, 가지 fuse |
| Heater | **high-side relay + low-side FET**(OFF 시 발열체 양단 무전위) | 40 W | 겨울 전용 | 1.7 A | 온도 퓨즈 직렬 |
| LED | buck CC 4채널 | 최대 26 W | 17 W | 26 W | string Vf < 약 21 V(buck headroom), cap 과온 derating |
| 24 V 직결 | PWM low-side + tach | pump 3(D5), coil fan 2 | 13 W | 17 W + 돌입 | 채널별 soft-start, 순차 기동, 가지 PTC |
| 24 V 차단 밸브 ×2 | H-bridge + end-switch | 전동 볼밸브(on/off) | 0 W | 동작 중 각 2~5 W | 순차 구동, 월 1회 시험 |
| 24 V 분기 밸브 ×2 | **0~10 V(또는 2~10 V) modulating actuator + 위치 feedback** | glycol 분기(공기 coil, 침지 코일) | 2~6 W(유지) | 동작 중 각 5 W | 대안: floating 3-point + potentiometer |
| 12 V buck | 24 → 12 V, 2 A | radiator fan 3, air pump, 순환·배기 fan, damper | 8 W | 12 W | |
| 5 V buck | 24 → 5 V, 2 A | Pi Zero 2 W + 카메라, 김서림 heater, 3.3 V 레일 입력 | 5 W | 9 W | |
| 3.3 V digital | 5 V → 3.3 V buck, **1 A** | ESP32(피크 약 500 mA), STM32G4, logic | 1 W | 2 W | |
| 3.3 V analog | 별도 LDO | RTD AFE, comparator 기준 전압 | 0.1 W | 0.2 W | digital과 분리 |
| 절연 3.3 V ×3 | 소형 절연 DC-DC | EC / pH·ORP / DO | 각 0.3 W | 각 0.5 W | |

- MISC 합계는 분기 밸브 유지 전력(2~6 W)만큼 늘어남 → 기준 문서의 기타 28 W를 **약 32 W**로 재산정 필요(40 °C fallback 약 170 W, 200 W 상한 이내)
- 모든 가지에 fuse 또는 PTC(배선 소선 보호)
- 입력 hot-swap 정격은 정상 7 A + 돌입 기준, pump 3대 순차 기동

## 3. TEC driver 설계 포인트
1. **구조**: LM5176 CV 운전, 바깥 전류 loop는 STM32G4 + INA240 약 1 kHz(내부 voltage loop crossover의 1/10 이하). LM5176 평균 전류 제한 = MCU 독립 HW 과전류 보호
2. **FB 주입 극성 (fail-safe)**: divider 기본값이 **출력 최소**가 되게 구성하고, DAC는 출력을 **올리는** 방향으로 주입. STM32 reset으로 DAC가 Hi-Z가 되면 출력은 최소로 감
3. **OVP 약 30 V**: FB 저항 open 등으로 출력이 폭주해도 TEC 2S Vmax(약 33 V) 이하에서 정지
4. **Seebeck pre-bias·역전류 (J-2)**: 동기식 4-switch를 FPWM으로 운전하면 전류 sink가 가능해, 정지 직후 Seebeck 약 4 V가 걸린 상태에서 설정값이 그보다 낮으면 **TEC에 역전류가 흘러 cold면을 가열**하고 입력으로 역급전함
   - 저부하는 DCM(diode emulation) 운전 — LM5176 지원 여부 datasheet 확인 필요
   - 기동 시 출력 전압을 먼저 측정해 그 값부터 ramp
   - INA240 음전류 감지 → 해당 string 차단
5. **출력 필터**: FB는 1차 출력단에서 취함. 2차 LC 필터는 loop 밖에 두고 damping RC로 Q ≤ 1. 출력 ripple 목표 ≤ 10% p-p
6. **f_sw 150~200 kHz**, 두 driver는 SYNC 180° interleave
7. **open string 판정**: 전압 상승 + 전류 약 0 → open 경보, 해당 cold 블록 밸브 닫는 시퀀스로 연결
8. **격리 밸브 interlock**: 밸브 end-switch "닫힘" 또는 위치 불일치 → 해당 string EN 차단
9. string staging: 25 W 미만은 1 string 운전, 매일 교대

## 4. 보호·interlock 체계 (MCU 독립, 이중 경로)

**1차 경로: 이산 logic → LM5176 EN / heater gate·relay**

| 입력 | 검출 회로 | 동작 |
|---|---|---|
| **hot loop 유량 상실** | **유량 pulse** 재트리거 monostable(missing pulse) → comparator. pump tach는 보조로 OR | TEC A/B EN 차단 ≤ 1 s |
| hot side 과온 | NTC + comparator(hysteresis), **open·short 모두 trip 쪽으로 판정되는 divider** | TEC EN 차단 |
| TEC 과전류·음전류 | LM5176 전류 제한, INA240 alert(window) | 해당 string 차단 |
| glycol 결빙(≤ 2 °C) | NTC + comparator(fail-safe divider) | TEC EN 차단 |
| cold 블록 밸브 닫힘·불일치 | end-switch(MCU·HW 양쪽 입력) | 해당 string EN 차단 + 경보 |
| heater: 수위·유량·과온 | float, 유량 pulse, NTC + comparator, 온도 퓨즈 | FET gate 차단 + high-side relay 개방 |
| **코일 본딩 전류 > 약 1 mA** | shunt + 증폭 + comparator | **heater 차단**(GFCI 역할) + 경보 |
| 누수(냉수 구역·bay), tray 넘침 | 전극형 → comparator | heater 차단, pump 정지, 경보 |
| STM32G4 hang | 외부 window watchdog | TEC·heater 차단 |

**2차 경로: 수동 소자, 전원·logic·MCU 모두와 독립**
- hot 블록마다 **bimetal thermal cutoff(NC, 70~80 °C, KSD301급)** → string 출력 직렬 또는 LM5176 입력 FET를 직접 차단
- heater: 온도 퓨즈(비복귀) 직렬

**fail-safe 규칙**
- EN은 **pull-down 기본 + active-high**: 배선 단선·커넥터 빠짐 = 차단
- latch는 **전원 투입 시 tripped 상태로 시작**, MCU self-test 후 해제
- 과온 trip 자동 reset은 **시간당 3회** 제한, 초과 시 수동 reset
- 펌웨어는 상태 읽기와 reset 요청만

## 5. 센서와 양액 접지
**양액에 닿는 금속·전극**: 316SS 침지 코일(→ glycol loop → Cu 블록, TEC 세라믹으로 절연), heater 피복, pump(마그네틱 구동), EC·pH·ORP·DO 탐침, 수온 RTD 피복

1. **화학 센서는 영역별 절연**(EC / pH·ORP / DO). 비절연 탐침 둘 이상 금지
2. **양액 기준 전위**: 침지 코일을 시스템 GND에 한 점 본딩. 본딩선 전류 감시 = 누설·전식 감시 + heater interlock(>1 mA)
3. **heater OFF 시 무전위**: high-side relay로 OFF 상태에서 발열체가 +24 V에 걸리지 않게 함
4. **TEC 단자 누설**: 단열 함 결로 시 TEC 단자(0~28 V) → GND 본딩된 Cu 블록 누설 가능 → **둘레 밀봉형 TEC**, lead 실리콘 마감, 함 기밀 + 흡습제
5. 탐침 입력 ESD TVS(보충 시 사람이 양액을 만짐), 탐침 케이블 차폐는 AFE 쪽 한 점 접지
6. T12 soak에서 TEC 0 / 50 / 100% 출력별 판독 변동, 본딩 전류로 검증

| 센서 | 인터페이스 | 연결 |
|---|---|---|
| EC, pH, ORP, DO | 절연 UART(EZO) → RS-485 | AFE 보드 → 제어 보드 |
| **제어용 수온 RTD(PT1000)** | ratiometric ADC | **STM32 직결**(백업 PI loop용) |
| glycol 공급·복귀, hot loop 온도 | RTD 또는 NTC | 제어 보드 / interlock용 NTC는 전력 보드 |
| 공기 온습도(챔버, 외기, bay) | SHT45 I²C(보드 내·짧은 케이블) | 제어 보드 |
| CO₂ | SCD41 I²C | 제어 보드 |
| 유량(양액, glycol, hot loop) | pulse | hot loop는 interlock에도 |
| 수위·누수·밸브 위치 | digital / 전극 / end-switch / 0~10 V feedback | |

## 6. MCU 역할과 통신
- **STM32G4**: TEC 전류 loop 2채널, heater, pump·fan PWM·tach, 밸브, interlock 상태·reset, **백업 수온 PI loop**(ESP32 상실 시 수온 RTD로 단독 운전, 공기 측은 안전 기본값), RTC 보유
- **ESP32**: 온도·습도 cascade 제어, 외기 feedforward, 운전 정책, power budget, MQTT, OTA
- **ESP32 상실 시**: STM32가 heartbeat 상실 감지 → 백업 PI로 수온 유지, 광주기는 RTC로 유지
- **RTC backup은 supercap**(배터리 사용 안 함 — 사용자 결정)
- **펌웨어 갱신**: ESP32 OTA → UART로 STM32 bootloader 갱신 경로(BOOT0·NRST 제어선 포함)
- Pi Zero 2 W: Wi-Fi로 홈서버 직접, 촬영 동기는 GPIO 또는 MQTT

## 7. 열·기구·EMC
- 전력 보드 주위 최대 약 50~55 °C 가정. 전해 커패시터 105 °C 장수명, 세라믹 우선
- LM5176 FET·인덕터는 동박 방열 + bay 기류, 40 °C fallback 점에서 온도 상승 확인
- 입력 CM choke·π filter, LM5176 interleave, SW node 면적 최소화, AFE 보드와 이격
- drip shield 아래, 커넥터는 아래를 향하지 않게

## 8. 결정 현황
1. 화학 센서 AFE: **추천 = 1차 Atlas EZO + 절연 carrier, 2차 자체 AFE** (감시 에이전트 동의) — 사용자 결정 대기
2. 보드 수: **추천 = 3장** (동의) — 사용자 결정 대기
3. 통신: **STM32↔ESP32 UART + CRC, AFE 링크 절연 RS-485** (감시 에이전트 권고 반영) — 사용자 확인 대기
4. 상세 순서: ① 입력 보호 + interlock(이중 경로) ② TEC driver(LM5176, DCM·OVP·FB 극성) ③ 센서 AFE·접지 ④ 나머지 driver ⑤ 회로도·PCB 배치
