# 회로 상세 03 v1.1 — 센서 AFE · 양액 접지 · 센서 인터페이스 (2026-12-11)

v1.1: REVIEW_016(N-1~N-7) 반영 — **침지 코일을 glycol loop와 절연 이음으로 분리**(shunt 우회 해소), 본딩 2선(Kelvin) 연속성·주기 self-test, Si diode, shunt 하단 CHASSIS/star 직결 + ESD TVS, 절연 소자 1차측 5 V, 양액 속 DC 전극 금지·PT1000 시스 처리, glycol loop 별도 누설 감시(TEC 단자), T12 공통모드 항목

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
| CHASSIS | 금속 프레임, radiator, hot loop 금속, 외피 금속 부품 | star에 1점(PE 대체 기준, ESD 경로) |
| GLY_BOND | glycol loop 금속(cold 블록, 공기 coil, 황동 QD, glycol pump 헤드) | **100 Ω shunt 경유** CHASSIS (TEC 단자 누설 감시, §1-5) |

- 4층 기판: L2 = GND 전면(구역별 분할은 slot이 아니라 배치로 분리, 절연 영역만 slot), L3 = 전원
- TEC 모듈 귀환은 입력단 바로 옆에서 star로 들어가므로 제어·절연 구역 아래를 지나지 않음(K-4)

### 1-3. 양액 기준 전위와 본딩 (v1.1)
- **양액에 닿는 도체**: 316SS 침지 코일, heater 피복(금속이면), pump(마그네틱 구동, 절연), 화학 탐침 4개, 수온 PT1000 시스, float switch
- **본딩 대상 정의**: 양액에 닿는 의도적 금속 전부(코일, heater 피복)를 **오직 본딩 shunt를 거쳐서만** GND에 연결. 다른 경로 금지
- **코일 전기 절연 (N-1)**: 침지 코일 양끝을 **절연 이음**(PVDF/PP 피팅 + 비도전 호스 구간)으로 glycol loop 금속과 분리. 이전 설계는 코일 → 황동 QD → glycol loop → CHASSIS의 약 0 Ω 경로가 100 Ω shunt와 병렬이라 누설 감시가 동작하지 않았음. inhibitor PG를 통한 잔여 병렬 경로는 수십 kΩ로 100 Ω 대비 무시 가능
- **양액 속 다른 도체 (N-5)**: 양액 안에서 DC로 여기되는 전극 금지(본딩 코일로 전류 → 전기분해·전식) → 탱크 수위는 **기계식 float switch**만 사용. 누수 전극은 양액 밖이라 유지. PT1000 SS 시스는 **절연 시스(PTFE 피복)** 또는 본딩 노드(shunt 상단)에 연결하고 케이블 차폐는 시스와 분리
- 결과: 양액 속 금속 본딩 노드는 316SS 코일(과 heater 피복) 하나뿐, 정상 본딩 전류 µA 이하 → 전식 위험 낮음. 절연 EZO 4영역은 각자 기준 전극으로 양액 전위를 따라가므로 측정 영향 없음

### 1-4. 본딩 전류 감시 (누설·전식 감시 + heater interlock)

| 항목 | 값 |
|---|---|
| 본딩선 | **2선(Kelvin)**: 코일 피팅에서 2가닥을 따로 내려 메인 보드까지. 한 가닥은 전류 경로, 한 가닥은 감지·연속성 확인 |
| shunt | 100 Ω, 0.25 W, 1%. **하단은 CHASSIS/star 직결**(AGND 아님, N-3) |
| 증폭 | **차동** 증폭 이득 10(shunt 양단 Kelvin 감지), 기준 1.65 V → ±1 mA = 0.65 ~ 2.65 V |
| trip | window comparator **±1 mA** → HEATER_EN 차단 |
| 과전류 보호 | shunt 양단 역병렬 **일반 Si 정류 diode**(≥ 1 A). Schottky 금지(0.1 V에서 µA~mA 누설로 측정 왜곡, N-2). heater 피복 파손 시 수십~수백 mA를 0.7 V로 clamp |
| ESD | 본딩 단자 → CHASSIS 사이 TVS(≥ 5 V, 정상 측정 영역 밖) — 보충 시 손에서 들어오는 ESD를 아날로그 회로 밖으로 우회 |
| 연속성 감시 | 2선 사이에 µA급 감지 전류 → 저항이 수 Ω을 넘으면(선 빠짐·shunt open) fault → HEATER_EN 차단 + 경보 |
| 주기 self-test | heater OFF 상태에서 MCU가 저항을 통해 **+1.5 mA / −1.5 mA 상당 시험 전류 주입** → window 양쪽 trip과 ADC 판독 확인(1일 1회). 시험 중 trip은 latch 입력에서 구분(시험 신호로 gating), 실패 시 heater 사용 금지 + 경보 |
| 모니터 | 같은 출력 → STM32 ADC, RC 약 10 ms |

- 이전 설계의 "증폭기 출력 고착·comparator 고장·본딩선 빠짐이 모두 0 mA = 정상으로 보이는" 문제를 연속성 감시 + self-test로 해소

### 1-5. glycol loop 누설 감시 (TEC 단자 누설)
- cold 블록이 결로되면 TEC 단자(0~28 V)에서 cold 블록(glycol loop)으로 누설이 생길 수 있음. glycol loop는 이제 양액 본딩과 분리됐으므로 **별도 채널**로 감시
- glycol loop 금속 → **100 Ω shunt → CHASSIS**, 같은 구조의 차동 증폭 + window(±1 mA) → **경보 + TEC 출력 제한**(interlock 차단이 아닌 펌웨어 경보, 지속 시 해당 string 격리)
- 이로써 DETAIL_01의 "본딩 전류 → TEC 경보" 항목은 이 채널로 대체

## 2. 화학 센서 (Atlas EZO 4영역 개별 절연)

### 2-1. 구성

| 영역 | EZO | 탐침 | 절연 소자 | 비고 |
|---|---|---|---|---|
| EC | EZO-EC | K 1.0 (EC 1.2~1.6 mS/cm 범위) | **I²C 절연(ISO1640급) + 1 W 절연 DC-DC 모듈** | EZO-EC 추정 소비 약 50 mA@3.3 V → ADM3260 여유 부족 |
| pH | EZO-pH | 실험실급 pH, BNC | **ADM3260**(I²C 2채널 + isoPower 150 mW, 2500 V rms, creepage 5.3 mm) | |
| ORP | EZO-ORP | ORP, BNC | ADM3260 | |
| DO | EZO-DO | galvanic DO | ADM3260 | |

- 4영역의 isolated GND는 서로, 그리고 시스템 GND와 연결하지 않음(REVIEW_013 K-2)
- **절연 소자 1차측은 5 V 레일**(N-4): ADM3260 isoPower 150 mW는 1차측 5 V 기준이고 3.3 V 1차측에서는 출력·효율이 낮아짐(효율 약 20~30%로 소자당 1차측 전류가 100 mA급 가능 — datasheet 곡선으로 확인). 3.3 V-D(1 A)는 ESP32 피크 500 mA와 함께 감당하기 어려움 → 5 V buck(2 A)에서 공급, 2차측은 3.3 V 또는 5 V(EZO 정격 내)
- isoPower 복사 EMI: ADI 권장 PCB stitching 커패시턴스(층간 중첩) 적용, Wi-Fi 안테나와 이격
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
| 탱크 float 2(**기계식 float switch만**, 양액 속 DC 전극 금지), tray 수위 | 접점 → pull-up + RC | STM32 + interlock(heater 조건) |
| 누수 전극 2 | 고저항 pull-up(µA급) → comparator | interlock + STM32 |
| 문 열림(reed) | pull-up + RC | STM32 |
| 밸브 end-switch 4, 분기 밸브 위치 0~10 V 2 | 접점 / 분압 → ADC | STM32 + interlock(차단 밸브) |
| 탱크 load cell(4점) | 로드셀 → **HX711급 24-bit 브리지 ADC를 탱크 아래 소형 보드에** | 디지털 2선 → ESP32 (아날로그 브리지 신호를 길게 끌지 않음) |

## 5. 잡음 대책 요약
1. 절연 4영역 + 탐침 차폐 한 점 접지
2. 메인 보드에서 절연 센서 구역은 전력 구역(SW node·인덕터·TEC 커넥터) 반대편
3. 아날로그 측정(RTD, NTC, 본딩 전류)은 AGND·3.3 V-A·VREFBUF, 측정 타이밍은 TEC PWM과 동기 샘플링(STM32)
4. EC 측정 중 pH 판독을 쉬는 시분할 측정(펌웨어, T12에서 필요성 확인)
5. T12 soak: TEC 0 / 50 / 100% 출력별 판독 변동, 본딩 전류 추이, **isoPower on/off·EC 여기 중 pH 변동**(절연 barrier 용량을 통한 공통모드 전류, N-6)

## 6. 남은 확인 항목
1. Atlas EZO 4종 소비 전류(3.3 V/5 V)와 절연 carrier 권장 회로 → EC 영역 전원 방식 확정
2. ADM3260 isoPower: 5 V 1차측 출력 전류·효율 곡선 vs EZO-pH/ORP/DO, 1차측 전류 → 5 V 예산 재계산
2-1. 침지 코일 절연 이음 부품(PVDF/PP 피팅, 비도전 호스 구간 길이), heater 피복 재질(금속 여부)
3. flow cell 형상(탐침 4개 + PT1000, 간격 ≥ 3 cm), 탐침 모델
4. MAX31865 3선식 결선과 $R_{ref}$ 부품
5. TCA9548A·PCA9615 배치와 외기 센서 케이블 길이
