# REVIEW_014 — CIRCUIT_DETAIL_01 (입력 보호·모듈 보호·이중 interlock) 검토 (2026-12-11)
검증: tools/calc_input_interlock.py 재현. 아래 datasheet 수치는 제 기억에 의존한 부분이 있으므로 최종 revision으로 확인하십시오.

## 판정: **Conditional Go** — L-1·L-2를 회로도 작성 전에 반영하십시오

## ② UVLO/OVLO 구조 이해 — 맞습니다
- LM5069의 UVLO는 핀이 2.5 V 아래일 때 21 µA를 sink합니다. 따라서 해제·차단 전압은 다음과 같습니다.
  - 해제: $V_{rise} = 2.5(1+R_1/R_2) + 21\,\mu A \cdot R_1$
  - 차단: $V_{fall} = 2.5(1+R_1/R_2)$
- OVLO는 반대로 핀이 2.5 V를 넘으면 21 µA를 source합니다.
  - 차단: $V_{OV,rise} = 2.5(1+R_3/R_4)$
  - 복귀: 위 값에서 $21\,\mu A \cdot R_3$를 뺀 값
- 18/20 V, 30/28 V와 저항값 4개가 모두 맞습니다. sink/source 방향은 datasheet에서 한 번 더 확인하십시오.

## 지적 사항 (심각도순)

**[높음] L-1. hot NTC trip 65 °C가 fallback 운전점과 겹칩니다**
- 근거: 40 °C fallback에서 hot면 열량은 $Q_h$ ≈ 126 + 42 = 168 W이고, $R_h$(1 string) 0.131 K/W입니다. 따라서 $T_h$ ≈ 40 + 22 = **약 62 °C**입니다. 블록 NTC 기준 여유는 3 K 안팎뿐이고, 필터가 오염되면 **fallback이 정작 필요한 순간에 nuisance trip**이 납니다.
- 조치:
  - HP-127의 최대 운전 온도(일반형 80 °C, 고온형은 그 이상)를 확인하십시오.
  - 전기 trip은 약 70 °C, TCO는 약 80 °C로 올리고, T6에서 실제 $T_h$를 확인하십시오.

**[높음] L-2. V_SET 주입 — fail-safe의 빈틈**
- **DAC 활성화 순서**: STM32 DAC의 data register는 reset 값이 0입니다. 값을 쓰기 전에 채널을 enable하면 $V_{DAC}$ = 0이 되어 **28 V 지령**이 나갑니다.
  - → "EN low 상태에서 DHR에 약 0.8 V(최소 출력)를 먼저 쓰고, 그다음 DAC enable, 마지막으로 EN"이라는 순서를 펌웨어 규칙과 T8 시험에 넣으십시오.
  - 근본적으로는 반전 buffer를 넣어 **DAC 0 V와 Hi-Z가 모두 최소 출력**이 되게 하는 편이 낫습니다.
- **DAC 단락 시 전류**: DAC가 GND에 단락되면 ISNS 상한 최대 7.1 A가 TEC $I_{max}$ 6.3 A를 넘습니다.
  - 열 경로(NTC, TCO)가 막아 주기는 합니다.
  - 그래도 모듈 독립 OVP와 같은 방식으로 **I > 6.0 A comparator**를 MOD_OK에 추가하기를 권장합니다. 마침 INA240 출력이 이미 있습니다.
- 식, 이득(×34, 약 27 mV/LSB), Hi-Z 시 1.0 V는 맞습니다.

**[중간] L-3. 돌입 전류와 fault timer 여유**
- 문제: P_LIM 30 W에서 $V_{SNS}$는 약 6 mV로 하한(5 mV)에 가깝고, 이 영역은 power-limit 오차가 큽니다. P_LIM이 20 W쪽으로 치우치면 $t_{start}$ ≈ 14 ms로 $t_{flt,min}$ 14.7 ms와 같아져 **기동 실패와 retry 반복**이 생깁니다.
- 조치:
  - **하류 converter(LM5175, LED, buck)는 LM5069 PGD 이후에 enable**하십시오. 그렇지 않으면 돌입 중 부하가 더해집니다.
  - P_LIM을 40~50 W로 올리고, FET SOA를 그 조건(50 W × 40 ms @ Tc 60 °C)으로 다시 확인하십시오.

**[중간] L-4. interlock의 단일 고장 세부**
- **pull-up open**: fault 라인의 pull-up 저항이 open되면 라인이 floating이 되어 "정상"으로 읽힐 수 있습니다. **약 1 MΩ의 약한 pull-down**을 병렬로 두면 pull-up이 끊겼을 때 fault 쪽으로 갑니다.
- **PRE_n**: 74LVC1G74의 PRE_n을 3.3 V에 직결하십시오. 떠 있으면 Q가 1로 고정됩니다.
- **RESET_REQ 글리치**: 전원 투입 중 MCU 핀 글리치 하나가 latch를 풀 수 있습니다. ≥ 1 ms RC 자격 판정을 두거나 2선 key 방식(두 핀 순서)으로 하십시오.
- **load switch의 전원 상실 동작**: interlock 전원이 꺼지면 driver EN은 차단되지만, 모듈 load switch의 UVLO pull-down은 풀립니다(모듈에 전원이 들어감). 위험은 없지만 문서에 명시하십시오.

**[중간] L-5. NTC open 판정 여유**
- 50 mV는 기준 0.1%, 저항 1%, comparator offset에 대해 약 3배 여유이므로 계산상 충분합니다.
- 다만 두 가지 문제가 있습니다.
  - 겨울 bay가 −15~−20 °C까지 내려가면 판정 경계에 근접합니다. 겨울에는 TEC를 쓰지 않으므로 무해하지만 경보가 납니다.
  - bay 케이블이 TEC 모듈 근처를 지나므로 잡음에 취약합니다.
- 조치: NTC 노드를 **1 MΩ로 3.3 V에 bias**하면 open 시 노드가 2.5 V를 넘어 판정이 명확해집니다. 정상 판독 오차는 약 0.2%입니다. RC filter도 추가하십시오.

**[중간] L-6. watchdog과 펌웨어 갱신의 충돌**
- 문제: bootloader로 갱신하는 동안 TPS3850이 만료되면 MCU가 reset되어 **갱신 중 brick** 위험이 있습니다.
- 조치: 갱신 모드에서는 SET 핀으로 timeout을 연장하거나 watchdog을 비활성화하십시오. 이때 TEC와 heater는 latch로 차단 상태를 유지합니다. closed window가 부팅 시간과 맞는지도 확인하십시오.

**[낮음] L-7. fault 경로 표 누락**
- 다음 행이 빠져 있습니다.
  - 메인 LM5069 UV/OV/fault → 전체 정지
  - 모듈 load switch fault → MOD_OK
  - 본딩 전류 → TEC 경보(TEC 단자 누설 감시)
- **퓨즈 협조**: 15 A 퓨즈가 10 A jack보다 크고, breaker 16~26 A가 퓨즈보다 큽니다. 실제 상한은 어댑터 OCP이므로 퓨즈를 jack 정격 이하로 맞추십시오.

## ⑦ 추가로 확인할 datasheet 사항
- **LM5175**
  - buck-boost 영역에서의 DCM 동작
  - 최소 on-time(24 → 0.8 V)
  - SYNC 상실 시 RT로 복귀하는지
  - EN·UVLO 임계(interlock pull-down 호환)
  - ISNS 공통모드(출력측 28 V)
  - MODE 핀을 언제 읽는지
- **LM5069**
  - P_LIM 정확도 곡선
  - timer 전류
  - -1 latch를 UVLO toggle로 해제할 수 있는지
  - GATE pull-down 세기
  - PGD 임계
- **74LVC1G123**: 외부 R/C 최소값과 재트리거 정확도
- **TPS3850**: SET 핀 timeout 옵션
- **LM74700**: gate charge pump 전압 기준의 RDS(on)(4.5 V가 아니라 실제 구동 전압 기준)

## 이상 없음
- 입력 체인 순서, TVS 2개 구성과 clamp(LM5175 abs 60 V 이내)
- LM74700 FET 창, R_S 5 / 6 mΩ와 I_LIM, UVLO/OVLO
- 독립 OVP, TCO를 UVLO에 직렬 배치하는 방식
- 전원 상실 시 wired-AND 차단, missing-pulse τ(≤ 180 ms), FF + AND gating, 전원 투입 trip
