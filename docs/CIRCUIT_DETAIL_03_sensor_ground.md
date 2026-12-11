# 회로 상세 03 — 센서 AFE · 양액 접지 · 센서 인터페이스 (2026-12-11)

기준: CIRCUIT_ARCH_v3.4, DESIGN_BASELINE v2.0 §10. 계산: `tools/calc_sensor_afe.py`.
부품 수치는 2026-12-11 조회본 기준(ADM3260, MAX31865). Atlas EZO 소비 전류는 datasheet 직접 조회가 안 되어 **추정값** — 구매 전 확인.

## 1. 접지 구조

### 1-1. 기준
- 전원은 외부 어댑터(SELV, PE 없음) → **시스템 GND = 어댑터 0 V**, 장비 안에서 한 점(star)으로 정의
- star 위치: 메인 보드 입력단 bulk 커패시터 GND 패드

### 1-2. GND 분할 (메인 보드)

| GND | 대상 | star 연결 |
|---|---|---|
| PGND | 입력단, TEC 모듈 귀환, heater, LED·pump·fan driver | star에 직접(굵은 동박) |
| DGND | STM32, ESP32, logic, 12 V / 5 V buck 출력측 | star에 1점 |
| AGND | RTD AFE(MAX31865), NTC 모니터, VREFBUF, 본딩 전류 증폭기 | star에 1점, 대전류 귀환 경로 밖 |
| ILK_GND | interlock 전용 LDO·comparator·latch | star에 1점 |
| ISO_EC / ISO_pH / ISO_ORP / ISO_DO | 절연 센서 영역 4개 | **연결 없음**(절연 경계) |
| CHASSIS | 금속 프레임, radiator, hot·glycol loop 금속, 외피 금속 부품 | star에 1점(PE 대체 기준, ESD 경로) |

- 4층 기판: L2 = GND 전면(구역별 분할은 slot이 아니라 배치로 분리, 절연 영역만 slot), L3 = 전원
- TEC 모듈 귀환은 입력단 바로 옆에서 star로 들어가므로 제어·절연 구역 아래를 지나지 않음(K-4)

### 1-3. 양액 기준 전위와 본딩
- **양액에 닿는 도체**: 316SS 침지 코일, heater 피복, pump(마그네틱 구동, 절연), 화학 탐침 4개, 수온 RTD 피복, 수위·누수 전극
- **본딩**: 침지 코일의 316SS 피팅에 전용 선(AWG 22 이상)을 체결 → 메인 보드 **본딩 단자** → 100 Ω shunt → AGND/star
  - 양액 전위가 시스템 GND에 고정됨 → 정전기·용량 결합으로 떠다니지 않음
  - 비절연 센서(수온 RTD, 수위 전극)의 기준이 명확해짐
- 다른 금속 loop(glycol·hot)는 CHASSIS로 본딩. glycol은 inhibitor PG라 약하게 도전성 → 코일과 glycol loop는 같은 전위군

### 1-4. 본딩 전류 감시 (누설·전식 감시 + heater interlock)

| 항목 | 값 |
|---|---|
| shunt | 100 Ω, 0.25 W, 1% |
| 증폭 | 차동 증폭 이득 10, 기준 1.65 V(3.3 V-A 분압) → ±1 mA = 0.65 ~ 2.65 V |
| trip | window comparator **±1 mA** (2.65 V / 0.65 V) → HEATER_EN 차단 + TEC 경보 |
| 모니터 | 같은 출력 → STM32 ADC (경향 기록, ±0.1 mA 분해) |
| 과전류 보호 | shunt 양단에 **역병렬 diode**(≥ 1 A): heater 피복 파손으로 24 V가 양액에 걸리면 수십~수백 mA → diode가 0.7 V로 clamp, shunt 손실 제한. 예: 양액 경로 100 Ω이면 240 mA, diode 손실 약 170 mW |
| 필터 | RC 약 10 ms (EC 측정 교류 여기·pump 잡음 제거) |

- 정상 상태 본딩 전류는 µA급 이하가 목표. 수십 µA 이상이 지속되면 절연 열화 경보(펌웨어)

## 2. 화학 센서 (Atlas EZO 4영역 개별 절연)

### 2-1. 구성

| 영역 | EZO | 탐침 | 절연 소자 | 비고 |
|---|---|---|---|---|
| EC | EZO-EC | K 1.0 (EC 1.2~1.6 mS/cm 범위) | **I²C 절연(ISO1640급) + 1 W 절연 DC-DC 모듈** | EZO-EC 추정 소비 약 50 mA@3.3 V → ADM3260(150 mW) 여유 부족 |
| pH | EZO-pH | 실험실급 pH, BNC | **ADM3260**(I²C 2채널 + isoPower 150 mW, 2500 V rms, creepage 5.3 mm) | |
| ORP | EZO-ORP | ORP, BNC | ADM3260 | |
| DO | EZO-DO | galvanic DO | ADM3260 | |

- 4영역의 isolated GND는 서로, 그리고 시스템 GND와 연결하지 않음(REVIEW_013 K-2)
- 절연 영역 사이 slot, slot 아래 전 층 동박 제거, creepage ≥ 2.5 mm(기능 절연)

### 2-2. 탐침 배치 (flow cell)
- 탐침 4개는 양액 loop의 **flow cell**에 장착(기존 기준: flow cell 앞뒤 차단 밸브 → 탐침 교체·교정 시 양액을 빼지 않음)
- 배치 순서(흐름 방향): **DO → pH → ORP → EC**. EC 탐침의 교류 여기 전계가 pH·ORP 고임피던스 측정에 섞이지 않게 EC를 하류 끝에 두고 탐침 간 간격 ≥ 3 cm
- 수온 PT1000도 flow cell에 두어 EZO 온도 보상과 같은 지점의 수온을 사용

### 2-3. 입력 보호
- **pH·ORP 신호선에는 일반 TVS를 달지 않음**: GΩ급 입력이라 TVS 누설(nA급)이 판독 오차가 됨. EZO 내부 보호 + BNC 차폐를 영역 GND에 연결해 정전기를 차폐로 흘림. 필요하면 pA급 누설 diode(BAV199급)만 사용
- EC·DO 신호선: 저정전용량 ESD TVS
- 탐침 케이블 차폐: 각 영역 isolated GND에 AFE 쪽 한 점 접지

### 2-4. 온도 보상과 교정
- ESP32가 STM32로부터 받은 수온(PT1000)을 EZO에 주기적으로 전달(온도 보상 명령)
- 교정 주기: EC·pH 2주, ORP·DO 월 1회(TEST_PLAN T12 결과로 조정). 교정 이력은 홈서버에 기록

## 3. 온도 측정

### 3-1. 제어용 수온 (STM32 직결)
- **PT1000 class A + MAX31865**(PT100~PT1000, 15-bit, 분해능 0.031 °C, 개방·단락 fault 검출, ±45 V 입력 보호, SPI)
- 3선식, $R_{ref}$ = 4.02 kΩ 0.1% (TC ≤ 10 ppm/°C)
- 정확도: PT1000 class A는 13 °C에서 ±0.18 °C, MAX31865 총 오차 최대 0.5 °C → **기준 온도계로 1점 교정**해 운전점(13 °C) ±0.1 °C 확보(T12에 교정 절차 포함). 제어에 중요한 것은 분해능·안정성이고 MAX31865 분해능은 0.03 °C
- MAX31865 fault 비트 → STM32가 백업 PI를 멈추고 안전값 운전 + 경보

### 3-2. 보조 온도 (NTC → STM32 ADC)
- 대상: glycol 공급·복귀, hot loop, heater, 화분, LED·cap, 모듈 NTC(커넥터 경유)
- 10 kΩ B3950 + 10 kΩ pull-up, **STM32 VREFBUF 2.5 V 기준(ratiometric)**, 12-bit + 16배 oversampling(유효 14-bit) → 13 °C에서 27.9 mV/K, 약 0.005 °C/LSB(분해능), 정확도는 NTC 공차(±0.2~0.5 °C)
- interlock용 NTC(hot 블록 2, glycol 1)는 **별도 소자**로 interlock 구역 comparator에만 연결(MCU용과 공유하지 않음 — 공통 고장 회피)

## 4. 그 밖의 센서 인터페이스

### 4-1. I²C 버스 구성 (ESP32)

| 버스 | 경로 | 장치 (주소) |
|---|---|---|
| I²C-0 (센서) | ESP32 → **TCA9548A mux** | ch0 챔버: SHT45(0x44), SCD41(0x62), 잎 IR MLX90614(0x5A), 분광 AS7341(0x39) / ch1 외기: **PCA9615 differential I²C** → 외기 SHT45(0x44) / ch2 bay: SHT45(0x44) / ch3 예비 |
| I²C-1 (화학) | ESP32 → 절연 소자 4개(비절연측 공유) | EZO-DO(0x61), EZO-ORP(0x62), EZO-pH(0x63), EZO-EC(0x64) — 각자 절연측 독립 |

- SHT45 3개가 같은 주소(0x44)라 mux로 분리, 케이블 구간도 채널별로 끊어 용량 제한
- 챔버 쪽 센서 보드는 고습 환경 → conformal coating(센서 감지부 제외), SHT45는 PTFE 막 필터 캡, 커넥터 밀봉형
- SCD41은 측정 순간 전류가 크므로 챔버 센서 보드에 로컬 bulk(47 µF) + 3.3 V LDO

### 4-2. 디지털·펄스 입력

| 신호 | 인터페이스 | 연결 |
|---|---|---|
| 유량 3개(hall, open-collector) | 5 V pull-up → RC → Schmitt 버퍼(3.3 V) | STM32 timer capture. hot loop 유량은 **같은 신호를 interlock missing-pulse 회로에도** 분기(버퍼 출력 2개로 분리해 한쪽 고장이 다른 쪽에 영향 없게) |
| pump·fan tach | 같은 방식 | STM32 capture, hot pump tach는 interlock에도 |
| 탱크 float 2, tray 수위 | 접점 → pull-up + RC | STM32 + interlock(heater 조건) |
| 누수 전극 2 | 고저항 pull-up(µA급) → comparator | interlock + STM32 |
| 문 열림(reed) | pull-up + RC | STM32 |
| 밸브 end-switch 4, 분기 밸브 위치 0~10 V 2 | 접점 / 분압 → ADC | STM32 + interlock(차단 밸브) |
| 탱크 load cell(4점) | 로드셀 → **HX711급 24-bit 브리지 ADC를 탱크 아래 소형 보드에** | 디지털 2선 → ESP32 (아날로그 브리지 신호를 길게 끌지 않음) |

## 5. 잡음 대책 요약
1. 절연 4영역 + 탐침 차폐 한 점 접지
2. 메인 보드에서 절연 센서 구역은 전력 구역(SW node·인덕터·TEC 커넥터) 반대편
3. 아날로그 측정(RTD, NTC, 본딩 전류)은 AGND·3.3 V-A·VREFBUF, 측정 타이밍은 TEC PWM과 동기 샘플링(STM32)
4. EC 측정 중 pH 판독을 쉬는 시분할 측정(펌웨어, T12에서 필요성 확인)
5. T12 soak: TEC 0 / 50 / 100% 출력별 판독 변동, 본딩 전류 추이

## 6. 남은 확인 항목
1. Atlas EZO 4종 소비 전류(3.3 V/5 V)와 절연 carrier 권장 회로 → EC 영역 전원 방식 확정
2. ADM3260 isoPower 출력 전류 vs EZO-pH/ORP/DO
3. flow cell 형상(탐침 4개 + PT1000, 간격 ≥ 3 cm), 탐침 모델
4. MAX31865 3선식 결선과 $R_{ref}$ 부품
5. TCA9548A·PCA9615 배치와 외기 센서 케이블 길이
