# 회로 아키텍처 v1 (CIRCUIT_ARCH_v1) — 2026-12-11

기준: DESIGN_BASELINE v2.0 (REVIEW_011 보완 포함). 목적은 회로 상세 설계 전에 **보드 분할, power tree, 보호 체계, 센서·접지 전략**을 고정하는 것이다. IC 이름은 후보이며 datasheet 확인 후 확정한다.

## 1. 보드 분할

| 보드 | 위치 | 내용 |
|---|---|---|
| **전력 보드** | bay 상단, drip shield 아래 | 24 V 입력 보호·hot-swap, TEC driver A/B(LM5176 ×2), heater driver, LED CC 4채널, pump 3·fan·밸브·damper driver, 12 V / 5 V buck, **HW interlock 로직** |
| **제어 보드** | 전력 보드 위 적층 또는 옆 | STM32G4(전력·보호 연동), ESP32(상위 제어·Wi-Fi·MQTT), 외부 watchdog, 디버그 포트 |
| **센서 AFE 보드** | 냉수 구역 bay 쪽 벽(탐침 케이블 최단) | 절연 EC / pH / ORP / DO, 수온 RTD, 유량·수위·누수 입력 |
| **카메라** | 상부 cap | Pi Zero 2 W + Camera Module 3 Wide, 녹색 보조 LED |

- 전력 보드와 제어 보드는 board-to-board 커넥터로 연결. 센서 AFE 보드는 **절연 경계 너머 디지털 신호(UART/I²C 절연)만** 제어 보드로 보냄
- 보드 간 케이블은 모두 잠금형 커넥터

## 2. Power tree v6

| 레일 | 공급원 | 부하 | 정상 최대 | 최악 | 후보 |
|---|---|---|---|---|---|
| 24 V 입력 | 외부 어댑터 24 V 240 W(40 °C derating 확인) | 전체 | 156 W | 166 W(40 °C fallback) | — |
| 입력 보호 | 역접(ideal diode 또는 PFET), TVS, **hot-swap + circuit breaker** | 24 V bus | 7 A | 8 A | LM74700 + LM5069(외부 FET) 등 |
| TEC A / B | LM5176 4-switch buck-boost ×2, 0.8~28 V(출력단 정격 ≥ 35 V) | TEC 2S string | 2.96 A / 16.9 V (string당) | 4.90 A / 25.6 V (1 string) | LM5176 + 외부 FET, INA240 |
| Heater | 24 V low-side FET + 직렬 relay | 40 W | 겨울 전용 | 1.7 A | 온도 퓨즈 직렬 |
| LED | buck CC 4채널 | 최대 26 W | 17 W | 26 W | 채널당 CC buck |
| 24 V 직결 | PWM low-side + tach 입력 | pump 3(D5), coil fan 2 | 13 W | 17 W + 기동 돌입 | 채널별 soft-start, 순차 기동 |
| 24 V 밸브 | H-bridge 또는 relay ×4 + end-switch 입력 | 전동 볼밸브 4(차단 2, 분기 2) | 0 W(정지 시) | 동작 중 각 2~5 W + 돌입 | 동시 구동 금지(순차) |
| 12 V buck | 24 → 12 V, 2 A | radiator fan 3, air pump, 순환·배기 fan, damper | 8 W | 12 W | — |
| 5 V buck | 24 → 5 V, 2 A | Pi Zero 2 W + 카메라, ESP32, 김서림 heater | 4 W | 8 W | — |
| 3.3 V | 5 V → 3.3 V | STM32G4, 센서, 로직 | 0.5 W | 1 W | — |
| 절연 3.3 V ×3 | 소형 절연 DC-DC | EC / pH·ORP / DO 영역 | 각 0.3 W | 각 0.5 W | — |

- 입력 hot-swap(eFuse) 정격은 정상 7 A + pump·fan·밸브 돌입 전류 기준으로 정함. pump 3대는 순차 기동
- Power budget manager 200 W 상한은 그대로. 겨울 heater와 여름 TEC 대전력은 동시에 일어나지 않음
- 40 °C fallback 1 string 출력 126 W → LM5176 입력 약 5.5 A(효율 95% 가정). 인덕터·FET·sense 저항은 이 점으로 설계

## 3. TEC driver 설계 포인트
1. **구조**: LM5176 CV 운전, 출력 전압 지령은 STM32G4 DAC → FB 노드 주입. INA240(고측 또는 저측)으로 string 전류 측정 → 바깥 전류 loop 약 1 kHz. LM5176 자체 평균 전류 제한은 MCU 독립 HW 과전류 보호
2. **출력단 정격 ≥ 35 V, 운용 상한 28 V**: 40 °C fallback 25.6 V + TEC 2S Vmax 약 33 V 고려 (REVIEW_011)
3. **f_sw 150~200 kHz**: 24 V → 0.8 V(duty 약 3%)에서 최소 on-time 여유
4. **출력 ripple ≤ 10% p-p**: TEC는 AC 성분만큼 Joule 열이 늘어 COP가 떨어짐 → 출력 LC 필터 추가 검토
5. **역바이어스 금지**: 단방향 driver라 cold면이 가열되는 일은 없음. 대신 정지 상태에서 TEC가 Seebeck 전압(2S, ΔT 40 K에서 약 4 V)을 출력 쪽에 걸 수 있으므로, 비활성 상태에서 출력 역류 경로를 확인
6. **격리 밸브 interlock**: cold 블록 밸브 end-switch가 "닫힘"이면 해당 string EN을 HW로 차단
7. **string staging**: 25 W 미만은 1 string 운전, 매일 교대 (기존 결정)

## 4. 보호·interlock 체계 (MCU 독립)

| 입력 | 검출 회로 | 동작 |
|---|---|---|
| hot-loop pump tach 상실 | 재트리거 monostable(missing-pulse 검출) → comparator | **TEC A/B EN 차단 ≤ 1 s** |
| hot side 과온 | NTC + comparator(hysteresis) | TEC EN 차단 |
| TEC 과전류 | LM5176 전류 제한 + INA240 alert | 해당 string 차단 |
| glycol 결빙(≤ 2 °C) | NTC + comparator | TEC EN 차단 |
| cold 블록 밸브 닫힘 / 위치 불일치 | end-switch(MCU와 HW 양쪽 입력) | 해당 string EN 차단 + 경보 |
| heater: 수위·유량·과온 | float, 유량 pulse 검출, NTC + comparator, 온도 퓨즈 | FET gate 차단 + relay 개방 |
| 누수(냉수 구역·bay), tray 넘침 | 전극형 누수 센서 → comparator | heater 차단, pump 정지, 경보 |
| STM32G4 hang | 외부 window watchdog | TEC·heater 차단 |

- 각 차단은 **latch**(flip-flop)로 유지하고, MCU 또는 수동 reset으로만 해제 → 원인이 사라졌다가 다시 생기는 반복 on/off 방지
- 차단 로직은 전력 보드의 이산 logic(AND gate, comparator)으로 구성. 펌웨어는 상태 읽기와 reset 요청만 함

## 5. 센서와 양액 접지
**양액은 도체**다. 양액에 닿는 금속과 전극을 정리하면 다음과 같다.
- 316SS 침지 코일 → 금속 피팅 → glycol loop → Cu 블록 (TEC 세라믹으로 전기 절연)
- heater 피복, pump(마그네틱 구동, 절연), EC·pH·ORP·DO 탐침, 수온 RTD 피복

**전략**
1. **화학 센서는 영역별로 절연**: EC / pH·ORP / DO를 각각 절연 전원과 절연 통신으로 분리. 같은 양액에 비절연 탐침이 둘 이상 있으면 접지 루프 전류로 pH가 크게 틀어짐
2. **양액 기준 전위 정의**: 침지 코일(또는 별도 SS 전극)을 시스템 GND에 **한 점**으로 본딩해 양액 전위를 고정. 절연 AFE는 각자 기준 전극을 사용
3. **누설 전류 감시**: pump·heater 절연 열화로 생긴 DC 누설은 코일 부식(전식)을 일으킴. 본딩선에 소전류 감시(shunt + 증폭) 추가 검토
4. **배치**: AFE 보드는 탐침 케이블을 짧게, 전력 보드(LM5176 SW node, 인덕터)에서 멀리. 탐침 케이블은 차폐, 차폐는 AFE 쪽 한 점 접지
5. T12 soak에서 TEC 0 / 50 / 100% 출력별 판독 변동으로 검증

**센서 인터페이스 요약**

| 센서 | 인터페이스 | 비고 |
|---|---|---|
| EC, pH, ORP, DO | 절연 UART/I²C | 방식 결정 필요 (§8) |
| 수온(양액, glycol 공급·복귀, hot loop) | RTD(PT1000) + ADC 또는 디지털 센서 | 제어용은 정밀도 ±0.1 °C |
| 공기 온습도(챔버, 외기, bay) | SHT45 I²C | 챔버는 응결 대비 PTFE 필터 |
| CO₂ | SCD41 I²C | |
| 유량(양액, glycol, hot loop) | pulse | hot loop는 interlock에도 사용 |
| 수위(탱크 float, tray), 누수 | digital / 전극 | |
| 밸브·damper 위치 | end-switch | |

## 6. MCU 역할과 통신
- **STM32G4**: TEC 전류 loop 2채널, heater, pump·fan PWM·tach, 밸브, interlock 상태·reset. 실시간 제어
- **ESP32**: 온도·습도 cascade 제어, 외기 feedforward, 운전 정책, power budget, MQTT, OTA
- STM32G4 ↔ ESP32: UART(프레임 + CRC) 또는 CAN-FD. ESP32가 멈춰도 STM32G4는 마지막 설정값으로 안전 운전, STM32G4가 멈추면 HW watchdog이 차단
- Pi Zero 2 W: Wi-Fi로 홈서버 직접 연결, ESP32와는 촬영 동기(GPIO 또는 MQTT)

## 7. 열·기구 조건
- 전력 보드는 radiator 배기 경로 위 → 주위 온도 최대 약 50~55 °C 가정. 전해 커패시터 105 °C 장수명, 세라믹 우선
- LM5176 FET·인덕터는 보드 동박 방열 + bay 기류. 40 °C fallback 점에서 온도 상승 확인
- drip shield 아래 배치, 커넥터는 아래쪽을 향하지 않게(물방울 유입 방지)

## 8. 결정이 필요한 항목
1. **화학 센서 AFE**: ① 상용 모듈(Atlas Scientific EZO 계열 + 절연 carrier) ② 자체 AFE(pH: 고임피던스 입력 AFE, EC: 임피던스 측정 AFE). 1차 시제품은 ①로 빨리 데이터를 모으고 ②는 2차로 하는 안을 추천
2. **보드 수**: 전력 + 제어 + AFE 3장(추천) vs 전력·제어 통합 2장
3. **STM32G4 ↔ ESP32 통신**: UART(간단) vs CAN-FD(잡음 강함, 확장성)
4. 다음 상세 순서 제안: ① 입력 보호 + interlock 로직 ② TEC driver(LM5176) 회로·부품 계산 ③ 센서 AFE·접지 ④ 나머지 driver ⑤ 회로도·PCB 배치
