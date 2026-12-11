# 고추냉이 1포기 스마트팜 — 설계 기준 문서 (Design Baseline)

- 버전: **v2.0** (2026-12-11, REVIEW_011 보완 포함, **TEC driver는 LM5175로 변경 — D69**) — REVIEW_010 반영: cold 블록별 차단 밸브(고장 string 격리), cold 블록 turbulator 필수·hot 블록 직렬, 공기 coil 분기 밸브 + cascade 제어, 팬케이크 코일, 운전점·fallback 재계산(`thermal_v20.py`), 도면 v12
- 이전: v1.9 (2026-12-10) — **상용품 구조로 전환**(사용자 승인, 비용): 맞춤 dual-circuit 블록 폐지 → 상용 Cu 수랭 블록(glycol 전용) + 양액 수조 침지 코일(316SS). RFQ_cold_block 보류
- 이전: v1.8 (2026-12-10) — REVIEW_008 반영: coil 공기측 한계(ε-NTU) 반영·풍량 110 m³/h, 유체 loop 압손 예산, air pump 소음 대책, RFQ_air_coil v3
- 이전: v1.7 — REVIEW_007 반영: 운전점 표 HP-127·MISC 28 W로 재계산, 시험 계획 v2, RFQ v2, LM5176 f_sw
- 이전: v1.6 — REVIEW_006 반영 (Go 판정), LM5176 + MCU 전류 loop, string staging, pump 흡입 조건
- 설계자: 재후 (HW 엔지니어, BMS/ESS 전문) + Claude / 독립 검토: 감시 에이전트 (REVIEW_001~004)
- 이 문서가 단일 기준(source of truth)이다. 설계 변경은 반드시 이 문서와 결정 로그(§13)에 반영한다.
- 계산: **`thermal_v4.py` (현행, 2차 loop·부하 분리)**, `thermal_v3.py`, `thermal_v2.py`(공통 함수)
- 도면: `wasabi_side_section_v12.svg` (v11은 개념도로 폐기) / 부품: `PARTS_SELECTION_v4.md` / 시험: `TEST_PLAN_v2.md` / 견적: `RFQ_air_coil_v3.md` (`RFQ_cold_block_v2.md`는 보류, 상용 블록 실측 미달 시 대안) / 운전점: **`thermal_v20.py`(현행)**, `optable_v18.py`(맞춤 블록 기준, 참고), 상용품 구조 `alt_cots.py`, 침지 코일 `immersion_coil.py`

---

## 1. 목적과 최상위 요구사항

| ID | 요구사항 |
|---|---|
| R1 | 고추냉이 **1포기**를 약 **2년 연속** 재배해 근경까지 수확 |
| R2 | 외형 **40(W) × 60(D) × 75(H) cm** (약 180 L, 사용자 승인 D17) |
| R3 | **관리 용이성 최우선**: 모듈 교체, 공구 없는 일상 관리, 표준 부품, 데이터 기반 정비 알림, 소모품 관리, 정비 모드 |
| R4 | 안전: 장비 내부 SELV만, 백업 배터리 없음, 고압가스 없음 |
| R5 | 데이터 최대 확보 |
| R6 | 영아 있는 집. 베란다 설치, 1 m에서 약 30 dB(A) 목표 |

## 2. 설치 환경과 설계점

- 서울 **비확장형 베란다**, 블라인드로 직사광선 거의 없음, 벽에서 약 10 cm 이격
- **운전 정책 (외기 기준)**

| 외기 | 수온 목표 | 공기 목표 | 조명 | 습도 |
|---|---|---|---|---|
| ≤ 32 °C | 13 °C | 14~15 °C | 정상 (최대 300 µmol) | RH 75~80% closed loop (coil 저온 운전 또는 환기) |
| 32~35 °C | 13 °C | 14~15 °C | 정상 | 전력 여유 내에서 제습, 상한 약 85% |
| 35~38 °C | 13 °C | 15 °C | **200 µmol 이하 감광** | 상한 약 85~89% |
| 38~40 °C | **15 °C** | **16 °C** | 감광 | 상한 약 90~95% (자연 평형) |
| 겨울 −5 °C | 13 °C | 13~15 °C | 정상 | 외기 환기로 75~80% |

- 수온 **16 °C hard limit** (경보 14 / 15 / 16 °C). 예외: string 고장 fallback 중 최대 24 h (§5.3)
- TEC string 1개 고장 시: 고장 string **cold 블록 차단 밸브로 격리** + **조명 소등**. 35·38 °C는 수온 15 / 공기 16 °C 유지, **40 °C는 수온 16 / 공기 17 °C(hard limit)까지만 유지** → 예비 cartridge 상비, 24 h 내 교체 (REVIEW_010 I-1, `thermal_v20.py`)

## 3. 재배 목표 조건

| 항목 | 목표 | 비고 |
|---|---|---|
| 수온 | 13 °C (±1 °C) | §2 정책 |
| 공기 | 주간 14~15 °C / 야간 13 °C | 20 °C↑ 생육 정지 |
| 습도 | RH 75~80% 목표, 폭염 시 자연 상한 허용 | 순환 fan 상시(잎 젖음 방지) |
| PPFD | 150~250 운전, 최대 300 µmol | 폭염 감광 |
| 광주기 | 12~16 h | |
| EC / pH | 1.2~1.6 dS/m / 6.0~6.5 | |
| DO | 포화도 ≥ 90% | air stone, 흡기 챔버 공기 |
| CO₂ | 챔버 ≥ 외기 − 150 ppm | 주간 최소 환기 |

## 4. 레이아웃

| 영역 | 위치 | 내용 |
|---|---|---|
| 상부 cap | 앞쪽 맨 위 (약 6 cm) | LED, 카메라, 녹색 보조 LED. **흡기 앞쪽, 배기 위쪽** |
| 재배 챔버 | 앞쪽 위 (34 × 35 × 45 cm) | 화분, **2차 loop 공기 coil(칸막이 내측, 코팅 fin HVAC 증발기형, 탈착식 QD) + 저속 fan 2개**, **경사 drain pan → 응결수 관 → bay 증발 tray**, coil 최상부 bleed 밸브, 순환 fan, 환기 흡기(도어 하단, 필터) |
| 냉수 구역 | 앞쪽 아래 (34 × 35 × 18 cm) | 분리형 탱크 + **침지 코일(316SS 3/8", 약 4 m, 뚜껑과 함께 들어 올려 분리)**, 양액 pump, flow cell, inline heater, **glycol 비례 밸브(코일 분기)**, **cold 블록 단열 함(칸막이 쪽)**, **glycol pump·팽창 탱크(정비 가능 위치)**, drip tray |
| 서비스 bay | 뒤쪽 전체 높이 (40 × 17 × 75 cm) | TEC cartridge hot side, 360 mm radiator(하단 외기 덕트, damper), **응결수 증발 tray(wick, radiator 배기 경로, 넘침 → bay 배수)**, 전장 보드(상단, drip shield, 교체 동선 옆), bay 배수 받침 |

- **TEC cartridge 배치**: **string당 1조 = cold 블록(Cu 40 × 80) + TEC 2개 + hot 블록(Cu 40 × 80)**, 2조. cold 블록은 냉수 구역 단열 함 안, TEC와 hot 블록은 칸막이를 관통해 bay 쪽. Hot loop는 **무누수 QD 2개**로 radiator와 분리(C-5)
- **챔버 환기 배기**: 배기 fan → **덕트로 장비 외피 상부 뒤쪽까지 직결**, bay와 완전 분리(C-3). Bay 통과 구간은 **단열 + 챔버 쪽 하향 경사**(덕트 내 결로가 챔버로 돌아오게, D-8)
- 외기 센서: 장비 **앞쪽 아래**, 차폐 cap. Bay 배기·radiator 배기는 위쪽 뒤로
- 단열: 측벽 VIP 20 mm, 칸막이 PU 40 mm, 냉수 구역 PU 30 mm
- 유리: 전면 소형 관찰창(삼중/Low-E), LED 창 저철분 복층

## 5. 열 설계 (thermal_v4.py)

### 5.1 냉각 구조 — 상용 Cu 수랭 블록 + 2차 glycol loop + 수조 침지 코일 (v1.9)
- **열 경로**: 챔버 공기 → 공기 coil, 양액 → 침지 코일 → **glycol** → cold 블록 → TEC → hot 블록 → hot loop → radiator → 외기
- **cold 블록**: 상용 **Cu** 40 × 80 mm 수랭 블록(TEC 2개용) × 2, glycol만 흐름. **Al 블록 금지**(Cu loop 갈바닉). **병렬 연결, 블록별 차단 밸브**(2-way **full-port** 전동 볼밸브 24 V, 황동 또는 316SS 본체(Al·아연 다이캐스트 금지), end-switch, 무전원 시 위치 유지 — NC solenoid는 상시 4~8 W 소모라 배제). **월 1회 자동 개폐 시험**(고착 방지, end-switch 확인), 정상 string 밸브가 닫힌 채 고착되면 위치 불일치 → 경보 + 해당 string TEC 차단
  - **고장 string 격리 (REVIEW_010 I-1)**: 멈춘 TEC 2개($K$ ≈ 1.07 W/K)는 hot(약 50 °C)→cold(약 11 °C)로 약 35~40 W를 역전도함. 밸브로 고장 string의 cold 블록을 glycol에서 분리하면 잔여 누설 약 1~2 W
  - **turbulator 필수 (REVIEW_010 I-2)**: 6 mm 원형 채널은 PG30 10 °C에서 층류(Re 500~1000) → 블록당 0.15~0.19 K/W. wire-coil turbulator 삽입으로 h 약 2배 가정 → 2 string 합성 0.052 K/W, 1 string 0.084 K/W. 구매 조건: **insert를 넣을 수 있는 채널 구조**(직선 관통·마개 탈착형). 대안: cold 블록 직렬 + 블록별 bypass 밸브(블록당 유량 2배, turbulator 없이 합성 약 0.075 K/W) — T2에서 비교. 미달 시 CNC 블록 또는 RFQ_cold_block_v2
- **hot 블록**: 같은 상용 Cu 블록 × 2, **직렬, 1.5 L/min 이상**(Re 약 4100, 블록당 약 0.07 K/W) → $R_h$ ≈ 0.096 K/W(2 string), 0.131 K/W(1 string)
- **2차 loop**: glycol 30% → 소형 pump → cold 블록 2개(병렬, 각 차단 밸브) → 분기 ① **공기 coil(비례 밸브)** ② **침지 코일(비례 밸브)** → 팽창 탱크 → pump. 밀봉
- **침지 코일**: 316SS 3/8"(9.5 mm), 약 4 m, **양끝 절연 이음으로 glycol loop와 전기 분리(D70)**, **납작한 팬케이크 나선 2단**(외경 약 28 cm, 1단 약 2 m, 단 간격 2~3 cm, 전체 높이 약 5 cm), PP 받침 다리로 바닥 2 cm 이격, **최저 수위 아래 완전 잠김**. 입출구는 수직으로 뚜껑 관통, 수면 위 구간 단열 슬리브, 뚜껑 위 QD — 뚜껑째 들어 올려 분리. 외측은 실제 열유속에서 자연대류 h 약 240 → 귀환수 jet·air stone으로 보강, 설계 $R$ 0.06 K/W($UA$ 약 17~21), **12.5 W/K 이상 필수**. 탱크 귀환수·air stone 기포가 코일을 지나도록 배치. 양액 쪽 접액 316SS만
- **제어 구조 (REVIEW_010 I-4)**: cascade — 수온 PI → **glycol 공급 온도 설정값** → TEC 전류. 공기 온도·RH → 공기 coil 밸브 개도 + coil fan. 양액만 냉각이 필요할 때(봄·가을 밤, 겨울 낮)는 coil 밸브를 닫아 과냉·과제습 방지. 반대로 공기만 필요할 때는 침지 코일 밸브를 줄임
- **전력 영향 (v1.9 1차 추정, v2.0에서 §5.3으로 대체)** (`alt_cots.py`): 맞춤 블록 대비 38 °C에서 +9 W(블록 0.05, 코일 0.05 K/W) ~ +28 W(블록 0.07, 코일 0.08, $R_h$ 0.09). 최악 가정(블록 0.08, 코일 0.12, $R_h$ 0.10)도 38 °C 182 W / 40 °C 186 W로 200 W 상한 이내
- **겨울**: **cold 블록 차단 밸브 2개 모두 닫음**(정지 TEC 누설 약 9 W 제거). 양액 heater → 침지 코일 → glycol → 공기 coil로 챔버 가열(야간 공기 가열 모드). 양액이 블록을 지나지 않으므로 양액 결빙 지점이 사라짐
- **coil fan: IP67 산업용, coil 상류(건조측) push 배치** (REVIEW_005 E-4)
- 공기 coil: 성능은 $UA_{eff} = Q/(T_{air,in}-T_{g,mean})$로 정의하며 공기측 열용량 한계 $UA_{eff} = \dot m c_p(1-e^{-UA_{phys}/\dot m c_p})$를 따름 (REVIEW_008 H-1). **설계 풍량 110 m³/h**($\dot m c_p$ ≈ 37 W/K), $UA_{phys}$ 약 25 W/K → **$UA_{eff}$ 약 18 W/K 설계, 12 W/K 이상 필수** (시제품 실측). coil fan 약 1300 rpm, 젖은 압손 ≤ 20 Pa, 소음 ≤ 22 dB(A). PC radiator는 응결 운전용이 아니므로 **사용 금지**(부식·곰팡이·bridging, D-1). 친수·epoxy 코팅 fin, FPI ≤ 14, 경사 drain pan, QD로 탈착
- UA 민감도(38 °C / 40 °C 총전력): 10 W/K 173 / 189 W, 12 W/K 166 / 181 W, 15 W/K 159 / 173 W, 20 W/K 153 / 165 W
- **습도 제어 knob 2개 분리**: glycol 온도 → coil 표면(ADP) 온도, coil fan 속도 → 현열량. 제습 모드(RH 80%, glycol 약 8.5 °C, ADP 약 9.5 °C)는 잠열/현열 비 약 0.31로 25~35 °C에서 reheat 없이 균형. 전력 여유가 있을 때만 (§2 표)
- 38~40 °C에서는 glycol(13~14 °C)이 이슬점 이상 → coil 거의 건조, RH 자연 평형(90~95%)

### 5.2 부하 (VIP, 공기 14~15 °C, RH 88%)

| 외기 | Q_air (챔버) | Q_w (양액측) | 합계 |
|---|---|---|---|
| 30 °C | 약 29 W | 약 12 W | 약 41 W |
| 35 °C | 약 34 W | 약 15 W | 약 49 W |
| 38 °C (공기 15 °C) | 약 35 W | 약 16 W | 약 51 W |
| 40 °C (공기 16 °C) | 약 36 W | 약 17 W | 약 53 W |

### 5.3 운전점 (v2.0, `thermal_v20.py`: HP-127 × 4, cold 블록 병렬 + turbulator, hot 블록 직렬 1.5 L/min, 침지 코일 0.06 K/W, $UA_{eff}$ 18 W/K)

| 조건 | TEC 전류 / string 전압 | TEC 전력 | 총전력 (LED 17 W, 기타 28 W, ×1.08) |
|---|---|---|---|
| 30 °C, 수온 13, 공기 14 | 1.97 A / 11.2 V | 약 44 W | 약 96 W |
| 35 °C, 수온 13, 공기 14 | 2.55 A / 14.5 V | 약 74 W | 약 129 W |
| 38 °C, 수온 13, 공기 15 | 2.92 A / 16.6 V | 약 97 W | **약 153 W** |
| 40 °C, 수온 15, 공기 16 | 2.96 A / 16.9 V | 약 100 W | **약 156 W** |

**단일 string fallback** (고장 string 격리, 조명 소등, 잔여 누설 1.5 W, 기타 28 W)

| 외기 | 유지 목표 | 전류 / string 전압 | 총전력 |
|---|---|---|---|
| 35 °C | 수온 15 / 공기 16 °C | 3.57 A / 18.9 V | 약 103 W |
| 38 °C | 수온 15 / 공기 16 °C | 4.46 A / 23.4 V | 약 143 W |
| 40 °C | **수온 16 / 공기 17 °C (hard limit)** | 4.90 A / **25.6 V** | 약 166 W |

- turbulator 없이는 정상 38 °C 175 W, fallback 40 °C 도달 불가 → **turbulator(또는 동급 블록)가 설계 성립 조건**
- 40 °C fallback은 string 전압 25.6 V → **LM5175 출력단(출력 커패시터·FET) 정격 ≥ 35 V, 운용 상한 28 V**로 상향(TEC 2S Vmax 약 33 V, REVIEW_011 ②-c). 장시간 운전 대상이 아니므로 **예비 TEC cartridge 1조 상비**, 고장 후 24 h 내 교체
- **fallback 시 환기도 정지**(현열·잠열 약 4~9 W 감소)해 수온 15 °C 복귀 여유 확보 (②-b)
- **수온 16 °C hard limit의 예외**: string 고장 fallback 중 최대 24 h까지 16 °C 운전 허용, 그 외에는 16 °C 초과 금지 (②-a)
- 이전 표(v1.8, 맞춤 블록 38 °C 129 W)는 `optable_v18.py`에 보존

- 민감도 (REVIEW_003): $R_c$·$R_h$가 각각 0.10이면 38 °C에서 약 190 W 이상 → 시제품 실측이 설계 성립의 전제
- string 전압 정상 운전 약 10~15 V (HP-127). **단일 string fallback은 약 19 V(HP-127, 40 °C·조명 소등), 범용 TEC면 19.9~22.1 V까지 필요 → TEC string driver를 4-switch buck-boost(TI LM5175, 출력 2.0~28.3 V)로 구성**하여 24 V bus 강하·TEC 저항 상승과 무관하게 전압 여유 확보 (REVIEW_005 E-2)
- **구동 구조 (F-2)**: LM5175은 CV 운전 + 출력 전압 지령(STM32G4 DAC/PWM-RC). STM32G4가 INA240으로 string 전류를 측정해 **바깥 전류 loop(약 1 kHz)** 구성. LM5175 전류 제한은 MCU 독립 하드웨어 과전류 보호로 사용. 스위칭 주파수 **150~200 kHz** (24 V → 0.8 V, duty 약 3%에서 최소 on-time 여유 확보, G-8)
- **string staging (F-1)**: 필요 냉각량이 약 25 W 미만이면 1 string만 운전, 운전 string을 매일 교대. 정지 판단은 hysteresis + 최소 on/off 시간. 출력 하한 0.8 V로 저전류 연속 운전이 가능해 on/off cycling 최소화

### 5.4 가열 (겨울)
- inline heater 40 W (FET + relay 이중 차단, 온도 퓨즈, 수위·유량 interlock)
- **겨울에는 glycol을 저유량 순환**(침지 코일 경유, 블록·coil 결빙 방지, C-2 대체). 양액은 블록을 지나지 않음. 정지 TEC 누설은 hot loop 정지 시 약 9 W → 외피 약 16 W + 9 W + 환기 3 W ≈ 28 W < 40 W
- Hot loop 냉각수와 2차 loop 모두 **glycol 30% 이상**
- 외기 덕트 **damper**: 가열 모드·정지 시 닫힘 (radiator 자연 통풍 차단)
- **겨울 야간 공기 가열 모드** (D-7): TEC 정지·cold 블록 밸브 닫힘 상태에서 heater로 데운 양액의 열이 침지 코일을 거쳐 glycol로 넘어가고, 공기 coil이 챔버 공기를 데움. 2차 loop는 이때 저유량 운전

## 6. 전원

- 외부 KC 인증 **24 V 240 W급**(40 °C derating 확인), 잠금형 커넥터(≥ 10 A)
- 24 V 입력 보호 → 24 V bus(interlock 차단 FET)
- 분기: **TEC string A/B driver (각각 LM5175 4-switch buck-boost, 2.0~28.3 V, 최대 6 A, 바깥 전류 loop)** / heater driver / LED CC 4채널 / **24 V 직결(공용 pump 3대 PWM, coil fan 2(IP67 24 V 모델))** / 12 V buck(air pump, radiator fan 3, 순환·환기 fan, 밸브, damper) / 5 V buck(김서림 heater, 3.3 V 입력, 절연 소자 1차측; 카메라는 24 V 급전 + 현지 buck) / 3.3 V buck(MCU, 센서; 5 V에서) → Isolated DC-DC(EC, pH, ORP, DO)
- 기타 부하(MISC) **28 W**로 재산정 (D5 3대 저속 9~15 W 반영, REVIEW_006 F-3). HP-127 기준 총전력 150 W 미만 유지
- Power budget manager **200 W 상한**, 우선순위: 수온 > 공기 온도 > 제습(glycol 저온) > 조명
- 보드는 radiator 배기 경로 위 → 전해 커패시터 105 °C·장수명, Pi 온도 derating 확인 (C-7)

## 7. 유체 회로

**양액 loop** (v1.9 단순화): 탱크(침지 코일) → 양액 pump → flow cell(앞뒤 차단 밸브) → inline heater → upflow 화분 → standpipe → 탱크
- 블록 우회 3-way 밸브 삭제. 양액 귀환수를 침지 코일 쪽으로 토출해 외측 열전달 확보
- 유량 0.5~1.5 L/min (화분 공급·DO 기준, 블록 난류 조건 불필요)
- 산소: air stone + linear air pump — **방진 mount + 흡음 함**, 소음 할당 ≤ 20 dB(A) (REVIEW_008 H-4)
  - **air 라인 check valve 필수**(정전 시 양액 siphon 역류 방지) + air pump는 최고 수위보다 위에 두거나 라인을 수면 위로 한 번 높이 띄움(D72)
  - **상시 운전**(DO on/off 제어 안 함). PWM은 야간 저소음 모드의 유량 감소에만 사용
  - **DO 경보**: 포화도 < 80% 경고, < 60% 알림(air pump·air stone 막힘을 간접 검출). DO 탐침은 galvanic(EZO-DO) 유지 → flow cell 유량 유지가 측정 조건
- 접액 재질: 식품 등급, **Cu·Al·황동 접액 금지**. **양액측 무누수 QD는 PP / PVDF / POM 또는 316SS** (황동은 glycol·hot loop에만, REVIEW_005 E-1)
- **양액 pump 흡입 strainer**(자갈 미립자·뿌리 조각 차단)
- **pump 흡입 조건 (F-3)**: 3대 모두 flooded suction(pump를 탱크·팽창 탱크 최저 수위보다 아래), air stone과 양액 pump 흡입구 사이 baffle·이격(기포 흡입 방지)

**2차 glycol loop**: glycol pump → cold 블록 2개(병렬) → [공기 coil(챔버, QD 탈착)] + [침지 코일(비례 밸브, QD 탈착)] → 팽창 탱크 → pump
- **금속: Cu/황동 + 316SS(침지 코일)** (블록 Cu, coil Cu 관 + 코팅 fin, QD 황동, 침지 코일 316SS). Al 금지. inhibitor PG에서 Cu–316SS 조합은 일반적으로 허용, T12 soak에서 glycol 색·pH 확인. 냉매는 **inhibitor 함유 PG 30%** (D-3)
- coil이 loop 최고점 → **bleed 밸브**
- 응결수: 화분 회수 금지 → 경사 drain pan → 관(**칸막이 관통부 trap + duckbill check 밸브**, 겨울 trap 건조 시에도 공기 누설 방지, F-5) → **bay 하단 증발 tray**(배수 받침 바로 위, radiator 출구 기류 안, TEC cartridge 인출 동선과 분리, 소요 약 8 W ≪ 배기 약 150 W). 넘침은 **전용 관으로 받침**에. 발생량 약 180 g/day(일반), 약 300 g/day(제습 모드) → wick 면적 ≥ 0.03 m². **tray 수위 상승 시 radiator fan 최소 속도 상향** 연동. Radiator 토출 일부를 tray로 돌리는 **deflector** (F-4, 시제품 증발량 실측)

**Hot loop**: cold plate(TEC hot side) → QD → 360 mm radiator → hot-loop pump → QD

**loop별 압손 예산** (REVIEW_008 H-3, T9에서 system curve 실측 후 갱신)
| 구간 | 양액 loop @ 1.5 L/min | glycol loop @ 1.0 L/min (PG30 10 °C) | hot loop @ 1.5 L/min |
|---|---|---|---|
| 블록 / 침지 코일 | 침지 코일 외측(없음) | cold 블록 병렬(turbulator 포함) 4 + 침지 코일 3 kPa | **hot 블록 직렬 6 kPa @ 1.5 L/min** |
| 공기 coil / radiator | — | 6 kPa | 3 kPa |
| QD 2개 | 4 kPa (**3/8" 구경**) | 3 kPa (3/8") | 3 kPa (3/8") |
| flow cell, heater, strainer(청결), 비례 밸브 | 6 kPa (밸브 완전 개방 Kv ≥ 0.5) | — | — |
| 배관·피팅 | 2 kPa | 2 kPa | 2 kPa |
| **합계 (목표)** | **≤ 20 kPa** | **≤ 16 kPa** | **≤ 16 kPa** |
- strainer 막힘 경보: 같은 pump 속도에서 유량 20% 저하

## 8. 조명
- LED 4채널 CC, 최대 약 26 W / 감광 17 W. 녹색 보조 LED

## 9. 제어와 보호
- **STM32G4**: TEC string A/B, heater, HW 보호 연동
- **ESP32**: 수온·공기·습도(glycol 온도 + coil fan + 환기) 제어, 외기 feedforward($UA$ 학습), 운전 정책(§2), power budget, MQTT
- **Pi Zero 2 W**: 카메라·업로드
- HW 보호(MCU 독립): TEC 과전류, hot side 과온, **hot-loop pump tach 상실 → 1 s 이내 TEC 차단**, **glycol pump 정지·glycol 결빙(≤ 2 °C) 감지**, cold block 결빙, heater 과온·퓨즈·수위·유량 interlock, 누수(냉수 구역·bay), float 수위, 탱크 분리, 밸브 위치 불일치, **증발 tray 넘침(→ bay 배수, 경보)**
- 고장 정책:
  - TEC string 1개 고장 → **고장 string cold 블록 밸브 닫음(격리)** + 조명 소등 + 경보. 35~38 °C 수온 15 / 공기 16 °C, 40 °C 수온 16 / 공기 17 °C (§5.3 fallback 표). 24 h 내 예비 cartridge 교체
  - **glycol 유량 상실 또는 coil fan 정지 → 조명 소등 + 환기 정지 + 경보** (공기 냉각 경로 상실, D-2·E-8). 38 °C에서 공기 약 24~25 °C 평형 → **예비 pump 교체 목표 24 h 이내**
  - hot-loop pump 정지 → 1 s 이내 TEC 차단
- **Pump 3개(양액·glycol·hot loop) 동일 기종** → 예비 1개로 어느 loop든 즉시 교체 (D-2)

## 10. 센서
v1.0 목록 1~18(4번 ×2) + coil 분기 유량 → **glycol 유량·공급/복귀 온도**, float 수위, hot-loop 온도·tach, heater 온도, 밸브 위치, 상부 cap 온도, bay 온도·누수, **증발 tray 수위**, **damper 위치**

## 11. 데이터·서버·물 관리
v1.0과 동일

## 12. 소모품·정비

| 품목 | 주기 |
|---|---|
| pH 전극 | 약 1년 (보정 1~2개월) |
| Galvanic DO 막·전해액 (Atlas EZO-DO, Lab Grade 탐침) | 막 손상·응답 저하 시 교체, 전해액 보충. 교정 월 1회 (2026-12-12 galvanic 유지 결정) |
| Air stone | 3~6개월 |
| Radiator·fan 필터 청소 | 월 1회 ($\hat R_h$ 알림) |
| 공기 coil 청소 | 분기 (QD로 탈착 후 세척) |
| 증발 tray·wick | 월 점검, **wick 3~6개월 교체**, 주기적 건조 운전, **가을에 tray 비우기**(겨울 결빙 방지) |
| 양액 pump strainer | 월 1회 세척 |
| 환기 흡기 필터 | 1~3개월 |
| Glycol (2차·hot loop, PG 30% + inhibitor) | 2년, 농도 점검 연 1회 |
| 예비품 | **공용 pump 1개**(3개 loop 공통, 24 h 내 교체), IP67 fan 1개, radiator fan 1개, 밸브 |
| TEC TIM | 2년 내 재도포 가능성 |
| Heater 온도 퓨즈 | 동작 시 |

## 13. 결정 로그
| # | 결정 | 이유 |
|---|---|---|
| D1~D27 | v1.2 참조 | |
| D28 | **2차 glycol loop + dual-circuit 냉각 블록** (coil 사양·금속은 D35·D37·D39로 대체됨) | 양액 접액 coil로는 크기 불성립 (C-1) |
| D29 | glycol 온도 조절로 습도 제어 (전력 여유 시) | 2차 loop의 부수 효과 |
| D30 | 외기별 운전 정책 표 (§2), 38 °C 초과 시 공기 16 °C·수온 15 °C | 전력 200 W 이내 유지 |
| D31 | 겨울 bypass 금지 → 블록 소유량, glycol 30%, 덕트 damper | 결빙 (C-2) |
| D32 | 챔버 배기 외부 직결 덕트 | bay 결로 (C-3) |
| D33 | Hot loop QD 2개로 cartridge 분리 | 정비 (C-5) |
| D34 | MISC 20 W, string 고장 시 조명 소등 정책, 양액 pump 예비 | C-6, B, C-8 |
| D35 | 공기 coil: 코팅 fin HVAC 증발기형, QD 탈착, PC radiator 금지 | D-1 |
| D36 | Pump 3개 동일 기종, glycol 유량 상실 시 조명 소등 | D-2 |
| D37 | 2차 loop 금속 Cu/황동 통일, PG 30% + inhibitor | D-3 |
| D38 | **응결수 증발 tray**(사용자 승인), 수동 비우기 없음 | D-5 |
| D39 | coil UA: 젖은 상태 ≥ 12 W/K 필수, 20 W/K 목표 | D-6 |
| D40 | 겨울 야간 공기 가열 모드 (heater → 침지 코일 → glycol → coil, v1.9에서 경로 변경) | D-7 |
| D41 | 배기 덕트 bay 구간 단열·챔버 쪽 경사, bleed 밸브, 도면 정합 | D-4, D-8 |
| D42 | **TEC string driver 4-switch buck-boost (0~28 V)** (사용자 승인) | 단일 string 전압 여유 (E-2) |
| D43 | 양액측 QD 수지/316SS, 황동은 glycol·hot loop만 | Cu 이온 독성 (E-1) |
| D44 | coil fan IP67 산업용 push 배치, radiator fan은 저소음형 유지 | 내습 (E-4) |
| D45 | 증발 tray bay 하단 이동, trap, 전용 overflow, fan 연동, wick 3~6개월, 가을 비우기 | E-5, E-6 |
| D46 | 공용 pump 24 V 직결 + PWM, 흡입 strainer, 장수명 대안 병행 검토 | E-3 |
| D47 | glycol 상실 시 환기도 정지, 예비 pump 24 h 내 교체 | E-8 |
| D48 | **TEC driver LM5176** (LM5177 대체) + CV·MCU 전류 loop + string staging (사용자 승인) | F-1, F-2 |
| D49 | pump flooded suction·baffle, MISC 28 W, D5 vs TL-B10 bench 비교 후 확정 | F-3 |
| D50 | tray deflector, duckbill check, coil fan 24 V 직결, coil 자체 UA 시험 rig | F-4~F-7 |
| D51 | 운전점 표를 HP-127·MISC 28 W로 재계산 (38 °C 약 129 W) | REVIEW_007 A |
| D52 | 시험 계획 v2: coil 2점 시험·matched RTD·풍량, hot box 냉각·가습, 실제 베란다 겨울 시험(1~2월), 열전대 in-situ 교정, 장기 soak·정비성·PPFD·제어·derating 시험 추가, 소음 할당 | G-1~G-3, G-6, G-7, G-9 |
| D53 | RFQ v2: coil Al blue fin 허용·DB/WB 정격점·압손 한도, 블록 Ti 관 OD 6 mm·1.5 L/min·Ti–Cu 브레이징 배제 | G-4, G-5 |
| D54 | LM5176 f_sw 150~200 kHz (최소 on-time 여유), T8에 최저 출력 연속 동작 확인 | G-8 |
| D55 | coil 모델 ε-NTU(공기측 한계), 설계 풍량 110 m³/h, $UA_{eff}$ 18 설계 / 12 필수, RFQ_air_coil v3(평상점 구속, WB 수정) | H-1, H-2 |
| D56 | loop별 압손 예산, QD 3/8" 구경, T9 system curve 실측 | H-3 |
| D57 | air pump 방진·흡음 함, 소음 할당 재배분(radiator 26 / coil fan 22 / pump 21 / air pump 20 / 기타 18) | H-4 |
| D58 | T12 DO 기준, T4 Wilson plot 층류 보정, 계산 스크립트 `python3 -I` 안전 로딩 | H-5, A |
| D59 | **상용품 구조 전환**: 상용 Cu 40 × 80 수랭 블록(cold·hot 각 2), 양액은 316SS 침지 코일로 glycol 경유 냉각, RFQ_cold_block 보류 (사용자 승인, 비용) | v1.9 |
| D60 | 양액 loop 단순화(블록·3-way 밸브 삭제), glycol 비례 밸브로 코일 분기 유량 조절 | v1.9 |
| D61 | glycol loop 금속 규칙에 316SS 추가, Al 블록 금지 | v1.9 |
| D62 | 공기 coil은 국내 소형 fin coil 제작(blue fin 표준 공정)으로 견적 유지 — 시판 chilled-water fan coil은 최소 수백 m³/h급으로 과대 | v1.9 |
| D63 | **cold 블록별 차단 밸브**(2-way 전동 볼밸브, end-switch)로 고장 string 격리, fallback 재정의(40 °C 수온 16 / 공기 17 °C), 예비 cartridge 상비 | REVIEW_010 I-1 |
| D64 | cold 블록 **turbulator 필수**, hot 블록 직렬 1.5 L/min, 운전점 `thermal_v20.py`로 재계산(38 °C 153 W) | I-2 |
| D65 | 침지 코일 팬케이크 2단·최저 수위 아래·뚜껑째 분리, 설계 R 0.06 K/W | I-3 |
| D66 | 공기 coil 분기 비례 밸브 + cascade 제어(수온 → glycol 설정 → TEC), 겨울 cold 블록 밸브 모두 닫음 | I-4 |
| D67 | 도면 v12(v10 기반), 잔여 불일치 정리, 블록 구매 시 재질·filler 확인 | I-5~I-7 |
| D68 | REVIEW_011: LM5176 출력단 ≥ 35 V·운용 상한 28 V, fallback 환기 정지, 16 °C 24 h 예외, 밸브 full-port·월 1회 시험·고착 로직, 블록 구매 조건(insert 가능), 직렬+bypass 대안 T2 비교 | REVIEW_011 |
| D69 | TEC driver **LM5176 → LM5175**: LM5176은 CCM 전용(역전류 가능), LM5175는 MODE 핀으로 DCM(diode emulation) 선택. 모듈 독립 OVP(V_OUT 분압 + comparator 30 V), 모듈 load switch LM5069-1(TCO는 UVLO 상단 직렬) | CIRCUIT_DETAIL_01 |
| D70 | 침지 코일 양끝 **절연 이음**(PVDF/PP + 비도전 호스)으로 glycol loop와 전기 분리, 양액 본딩은 2선 + 100 Ω shunt(→ CHASSIS) 단일 경로, 양액 속 DC 전극 금지(수위는 기계식 float), glycol loop 별도 누설 감시 | REVIEW_016 / CIRCUIT_DETAIL_03 v1.1 |
| D71 | REVIEW_017: 입력 퓨즈 15 A T + 커넥터 ≥ 15 A, 24 V 직결 부품 ≥ 60 V, TEC 모듈 커넥터 2×10(VIN·PGND 각 4핀), MOD_OK 기동 blanking, EN 직렬 10 kΩ, AGND_S 10 Ω, BIAS는 모듈 VIN 있을 때만, V_SET sink blanking 중 0. **TEC 모듈 회로도 rev A** (`hw/tec_module/`) | REVIEW_017 / CIRCUIT_DETAIL_02 v1.2 |
| D72 | DO 탐침 galvanic(EZO-DO) 유지(사용자 결정), air 라인 check valve, air pump 상시 운전, DO 경보 80 % / 60 % | 2026-12-12 사용자 |
| D73 | TEC 모듈 회로도 rev B: 전원/신호 커넥터 분리(Mini-Fit 2×2 + keyed box header 2×8), 외부 boot diode, VOSNS 출력 커패시터, RT 150 k, SYNC AC 결합, REF_OUT 차동 측정, OT 90 °C, 심볼–footprint pad 자동 검사 | REVIEW_018 / LM5175 datasheet / DETAIL_02 v1.3 |

## 14. 미결 / 다음 단계
1. **REVIEW_010 판정 P0 Go**: 상용 블록 2~3종 + turbulator + 침지 코일 구매 → P0 bench(T1, T2), RFQ_air_coil_v3 발송. P2는 hot box 준비 후
1-1. **회로 설계 착수**: power tree v6, 보드 분할, TEC driver·센서 AFE·보호 회로
2. 겨울 실환경 시험은 2027년 1~2월 실제 베란다에서 진행
3. TE Technology datasheet·견적, 국내 조달
4. D5 vs TL-B10 bench 비교
5. 광, 전장 상세(power tree v6), 회로, 기구 상세, 소프트웨어
