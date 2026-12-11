# 회로 상세 02 v1.1 — TEC driver 모듈 (LM5175) (2026-12-11)

v1.1: REVIEW_015(M-1~M-6) 반영 — 모듈 load switch R_S 6 → 5 mΩ·저입력 출력 상한 정책, C_c 1.5 µF → 330 nF, 인덕터 포화 사양 강화(합금 분말), V_SET 최소 출력의 열적 의미 정정·EN 규칙, 모듈 LDO 60 V·INA240 내부 mid-supply REF·BIAS는 12 V 레일, 출력 polymer 50 V

기준: CIRCUIT_ARCH_v3.2, CIRCUIT_DETAIL_01 v1.2. 계산: `tools/calc_tec_module.py`.
LM5175 datasheet 수치는 2026-12-11 조회본 기준. 설계식 일부는 추출 과정에서 깨진 부분을 재구성한 것이므로 **TI LM5175 quickstart 계산기·SIMPLIS(또는 PSpice) 모델로 재확인**한다.

## 0. 이번 단계에서 확정·변경한 사항
1. **HP-127 최대 운전 온도 = 80 °C로 판단**: 같은 HP 계열 datasheet(HP-127-1.4-1.15-71)의 운전·보관 온도가 −40~+80 °C. HP-127-1.4-1.5-74 개별 datasheet로 최종 확인 필요
   - → **TCO를 80 °C → 75 °C(±3 °C 등급)로 낮춤**. hot 블록 75 °C + TIM 온도차 약 2.5 K = 모듈 hot면 약 77.5 °C < 80 °C
   - 전기 trip 70 °C 유지, fallback 운전점 약 62 °C와 8 K 여유
2. **TEC는 potted(둘레 epoxy 밀봉, 품번 끝 "P") 사양으로 구매**: REVIEW_012 J-4(단열 함 결로 시 TEC 단자 누설) 대책. 판매처 표 기준 DTmax가 74 → 72 °C로 약간 낮아짐 → T3에서 실특성 측정 후 운전점 재계산
3. **V_SET 최소 출력 1.0 V → 2.0 V**: 최소 1.0 V를 만들려면 FB 분압비가 0.8이 되어 loop 이득이 통상(28 V 설정 시 약 0.03)의 약 27배가 되고, 보상 저항이 수백 Ω까지 내려감. 최소 2.0 V(분압비 0.40)로 타협. 2.0 V에서 TEC 전류는 약 0.5 A, **전기 입력은 약 1~2 W이지만 ΔT ≈ 0이면 흡열은 약 15 W**(저전류일수록 COP가 높음, M-4). 따라서 "최소 출력"은 안전 상한일 뿐 정지가 아님 → **TEC를 쓰지 않을 때는 반드시 EN low**(펌웨어 규칙, T8 확인). ΔT가 크면 Seebeck(약 4 V) > 2.0 V라 DCM에서 전류가 흐르지 않음
4. **출력 2차 LC 필터 삭제**: 출력 커패시터만으로 TEC 전류 ripple이 0.2~0.5%로 목표 10%보다 훨씬 작음(§4). 커넥터 쪽에 ferrite bead + 1 µF footprint만 남김(EMI 대응용)

## 1. 동작 조건

| 항목 | 값 |
|---|---|
| 입력 | 18~30 V (메인 LM5069 UVLO 18 V / OVLO 30 V), 정격 24 V |
| 출력 | 2.0~28.3 V, 연속 최대 5.0 A (40 °C fallback 25.6 V / 4.9 A) |
| 부하 | HP-127 2S string, 전기 저항 약 4 Ω + Seebeck 역기전력(느림) |
| f_sw | 200 kHz (STM32에서 SYNC, 모듈 A/B 180° 위상), RT는 약 175 kHz로 설정(외부 SYNC가 내부보다 높아야 함) |
| MODE | **DCM + hiccup** (49.9 kΩ to AGND) |

## 2. 운전점별 전류

| 운전점 | 입력 | 모드 | duty | 인덕터 평균 | ripple | peak | 도통 손실 |
|---|---|---|---|---|---|---|---|
| 정상 40 °C (16.9 V / 2.96 A) | 24 V | buck | 0.70 | 2.96 A | 1.67 A | 3.79 A | 약 0.3 W |
| fallback 40 °C (25.6 V / 4.9 A) | 24 V | boost | 0.06 | 5.50 A | 0.50 A | 5.75 A | 약 1.1 W |
| fallback 40 °C | 18 V (UVLO 직전) | boost | 0.30 | 7.34 A | 1.78 A | 8.23 A | 약 1.9 W |
| 설계 최대 (28 V / 5 A) | 18 V | boost | 0.36 | 8.19 A | 2.14 A | **9.26 A** | 약 2.3 W |
| 저부하 (5 V / 0.8 A) | 24 V | buck→DCM | 0.21 | 0.80 A | 1.32 A | 1.46 A | — |

- 24 V → 1~2 V(duty 약 4~8%)에서 on-time 약 210~420 ns. LM5175 최소 on-time은 datasheet 추출본에 없음 → T8에서 최저 출력 연속 동작 확인. 경부하는 DCM으로 넘어가 pulse skip

## 3. 부품값

| 부품 | 값·사양 | 근거 |
|---|---|---|
| 인덕터 L | **15 µH**, **I_sat(30% 감소) ≥ 18 A 또는 L(22 A) ≥ 50%**, soft saturation **합금 분말 코어(유기 binder 열화 없는 계열)**, I_rms ≥ 9 A, DCR ≤ 15 mΩ | buck 최악 리플 기준 17.5 µH, boost 최악 기준 10.3 µH 사이. peak 9.3 A, cycle-by-cycle 한계 최대 22 A에서도 인덕턴스 유지 (M-3) |
| R_CS (CS–CSG, 저측 FET 직렬) | **10 mΩ**, 1 W, Kelvin | buck valley 한계 5.3 / 7.6 / 9.8 A, boost peak 한계 11.9 / 17.0 / 22.1 A → 최소 한계(11.9 A)가 설계 peak 9.3 A의 1.28배 |
| R_ISNS (출력, 평균 전류 제한 + INA240 공용) | **8 mΩ**, 1 W, 4단자 | 5.4 / 6.25 / 7.1 A |
| FET ×4 (Q1·Q2 입력측, Q3·Q4 출력측) | 전부 **60 V**(공용), R_DS(on) ≤ 8 mΩ @ 6 V, Q_g ≤ 20 nC, plateau < 4 V | TI 권장(입력측 60 V, 출력측 20 V 이상). VCC 65 mA 한계: 4 × 20 nC × 200 kHz = 16 mA |
| 입력 커패시터 | 50 V X7R 10 µF × 4 + 100 µF 50 V hybrid polymer(감쇠용) | buck RMS 최대 약 2.5 A. 모듈이 bulk를 자체 보유(K-4) |
| 출력 커패시터 | 50 V X7R 10 µF × 4 + 100 µF **50 V** polymer × 2 (유효 약 220 µF, ESR 약 10 mΩ) | §4 ripple. boost 최악 ripple 전류 약 3.7 A rms(2개 분담) 이상 정격 (M-5) |
| C_SS | **68 nF** → 10.9 ms | $t_{SS} = C_{SS}\cdot 0.8\,\text{V}/5\,\mu\text{A}$ |
| C_SLOPE | 220 pF 초기값 | TI 예제 100 pF, 재구성 식 약 235 pF → quickstart로 확정 |
| BIAS | **메인 보드 12 V 레일을 커넥터로 공급**(+1 µF) | V_OUT 연결은 fallback에서 V_OUT > VIN이라 이득이 없고 Seebeck 영향도 받음. 12 V면 VCC LDO 손실 약 0.4 → 0.1 W (M-5) |
| VCC | 1 µF to PGND | datasheet 필수 |
| EN/UVLO | 모듈 쪽 100 kΩ pull-down + 1 µs RC, 독립 OVP·과전류 comparator가 open-drain으로 끌어내림 | operating 임계 1.23 V, shutdown < 0.4 V |

**FB와 V_SET (전류 sink)**
- $R_t$ = 100 kΩ, $R_b$ = **66.5 kΩ** → $V_{OUT,min} = 0.8\,(1 + R_t/R_b) = 2.00$ V
- DAC → 10 : 1 분압 → op-amp → NPN + $R_e$ = **1.24 kΩ** → FB 노드 전류 sink

$$V_{OUT} = 0.8\left(1+\frac{R_t}{R_b}\right) + \frac{V_{DAC}/10}{R_e}\,R_t \qquad (2.0 \sim 28.3\ \text{V},\ 6.4\ \text{mV/LSB})$$

## 4. 출력 ripple (TEC 전류 ripple)

| 운전점 | 출력 전압 ripple | TEC 전류 ripple | 비율 |
|---|---|---|---|
| 정상 40 °C | 21 mV p-p | 5 mA | 0.18% |
| fallback 40 °C | 65 mV p-p | 16 mA | 0.33% |
| 설계 최대 | 83 mV p-p | 21 mA | 0.42% |
| 저부하 | 17 mV p-p | 4 mA | 0.53% |

- 목표(≤ 10% p-p) 대비 충분 → 2차 LC 필터 불필요. TEC의 AC 임피던스는 전기 저항(약 4 Ω)으로 계산

## 5. 보상 (peak current mode)
- 오차 증폭기 $g_m$ = 1.27 mS, current sense 이득 5 → $G_{cs} = 1/(5 R_{CS})$ = 20 A/V
- FB 소신호 분압비 = $R_b/(R_t+R_b)$ = 0.40 (V_SET 방식 때문에 출력 전압과 무관하게 일정)
- 목표 crossover **4 kHz**: boost 최악(18 → 28 V, 5 A) RHP zero 24.6 kHz의 1/6

$$f_{RHP} = \frac{R_{OUT}(1-D)^2}{2\pi L}$$

| 소자 | 값 | 근거 |
|---|---|---|
| $R_c$ | **549 Ω** | $R_c = \dfrac{2\pi f_c C_{OUT}}{0.40\, g_m\, G_{cs}}$ ≈ 545 Ω |
| $C_c$ | **330 nF** | zero 약 0.9 kHz(≈ $f_c$/4). µF급 $C_c$는 EA 출력 전류(수십~100 µA)로 COMP slew가 느려 기동 overshoot·staging·hiccup 복귀가 늦어짐 (M-2). PM 약 70° 이상 예상 |
| $C_{c2}$ | **2.7 nF** | 고주파 pole 약 100 kHz |

- boost에서는 전류 이득이 $(1-D)$배로 줄어 $f_c$ ≈ 2.6 kHz → RHP zero 대비 더 안전
- phase margin(목표 ≥ 45°)은 **SIMPLIS로 확인**: 입력 18 / 24 / 30 V × 출력 2 / 17 / 28 V × 부하 저항 3.6 / 4 / 5 Ω(TEC 저항 온도 변화). 기동 과도(soft-start 끝 overshoot) 포함. Seebeck은 열 시정수(수 초) 성분이라 loop 대역에서는 전기 저항만 보임
- **MCU 바깥 전류 loop 대역은 50 Hz 이하**(inner 4 kHz의 1/10보다 충분히 낮게, TEC 열 시정수는 수 초)

## 6. 측정·보호 회로 (모듈 안)

| 회로 | 값 | 비고 |
|---|---|---|
| INA240**A1**(20 V/V) | 8 mΩ 공용, **REF1 → VS, REF2 → GND(내부 mid-supply 1.65 V)** | −0.2 A → 1.618 V, 5 A → 2.45 V, 6 A → 2.61 V, 7.1 A → 2.79 V (3.3 V ADC 범위 안) |
| 과전류 comparator | 2.61 V (6.0 A) | **모듈 3.3 V(VS) 분압에서 임계 생성** → INA240 mid-supply와 함께 ratiometric |
| 음전류 comparator | 1.618 V (−0.2 A) | 여유 32 mV vs 오차 합 약 ±5 mV |
| 독립 OVP | V_OUT 별도 분압 → 30 V | |
| 모듈 3.3 V | 24 V → 소형 LDO(모듈 로컬), **입력 정격 ≥ 60 V** | TVS clamp 53 V 과도 대비 (M-5) |
| MOD_OK | PGOOD ∧ ¬OVP ∧ ¬과전류 ∧ ¬음전류 ∧ 모듈 NTC 정상 | push-pull high = 정상 |

- 정지 시 역급전 경로 없음: Q4(출력측 high) body diode는 SW2 → V_OUT 방향, Q3는 GND → SW2 방향이라 TEC Seebeck 전압(V_OUT 쪽 +)이 입력으로 흐를 경로가 없음. 출력 커패시터만 Seebeck 전압으로 충전

## 6-1. 모듈 입력 전류와 load switch (M-1)

| 조건 | 모듈 입력 전류 | load switch 한계 |
|---|---|---|
| fallback 25.6 V / 4.9 A, 입력 24 V | 약 5.5 A | — |
| fallback, 입력 18 V | **약 7.3 A** | |
| 설계 최대 28 V / 5 A, 입력 18 V | **약 8.2 A** | v1(6 mΩ): 최소 8.1 A → latch 위험 |

- **load switch R_S 6 → 5 mΩ**: I_LIM 9.7 / 11.0 / 12.3 A, breaker 16 / 21 / 26 A
- **정책**: 24 V bus < 21 V이면 TEC 출력 상한을 낮춤(power budget 140 W). 메인 LM5069(5 mΩ, 최소 9.7 A)도 18 V에서 총 약 9.4 A로 근접하므로 같은 정책으로 보호. 정상 bus 전압은 23 V 이상

## 7. 손실·열
- 최악(18 V → 28 V / 5 A) 도통 손실 약 2.3 W + 스위칭·게이트·코어 약 1~1.5 W → 모듈당 약 4 W(BIAS 12 V 공급으로 VCC 손실 0.1 W). 정상 40 °C(24 V, buck)는 약 1 W
- 4층 모듈(약 60 × 50 mm), FET·인덕터 아래 thermal via, bay 기류. 모듈 NTC로 FET 근처 온도 감시

## 8. 남은 확인 항목
1. HP-127-1.4-1.5-74(P) 개별 datasheet: 최대 운전 온도, potted 사양 특성
2. LM5175: 최소 on-time, RT–주파수 식, SYNC 상실 시 RT 복귀, buck-boost 전이 구간의 DCM 동작, MODE 핀 판독 시점, SLOPE 식
3. SIMPLIS 또는 quickstart로 loop 안정성(18 / 24 / 30 V 입력 × 2 / 17 / 28 V 출력)
4. T8에 추가: 최저 출력 연속 동작, DCM 진입·역전류 없음, SYNC 상실, 모듈 손실 온도, V_SET 기동 순서
