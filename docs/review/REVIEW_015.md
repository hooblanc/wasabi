# REVIEW_015 — CIRCUIT_DETAIL_02 (TEC 모듈) + 블록도 v4 + DETAIL_01 v1.2 검토 (2026-12-11)
검증: tools/calc_tec_module.py 재현, bd_v4.png

## 판정: **Conditional Go** — M-1·M-2를 반영한 뒤 SIMPLIS·quickstart 확인으로 진행하십시오

## 지적 사항 (심각도순)

**[높음] M-1. 모듈 load switch 전류 한계가 저입력 fallback과 겹칩니다**
- 문제: DETAIL_01은 모듈 입력을 "5.5 A(24 V 기준)"로 잡았습니다. 그러나 DETAIL_02의 운전 범위는 입력 18 V까지입니다.
- 근거: 18 V 입력에서 모듈 입력 전류는 다음과 같습니다.
  - fallback(25.6 V / 4.9 A): $125/(0.95\times18)$ ≈ **7.3 A**
  - 설계 최대(28 V / 5 A): ≈ **8.2 A**
  - LM5069-1의 I_LIM 최소값 8.1 A(6 mΩ)에 닿습니다. latch형이라 **fallback 도중 해당 string이 꺼진 채 복구되지 않습니다**.
- 조치(택1): load switch $R_S$를 5 mΩ(최소 9.7 A)로 바꾸거나, "입력 < 21 V이면 fallback 출력 상한을 낮춘다"는 정책을 넣으십시오.
- 메인 LM5069도 18 V에서 총 9.4 A로 최소 9.7 A에 근접합니다. 정상 상황의 버스 전압은 23 V 이상이라 실제 위험은 낮지만, 계산 표에 명시하십시오.

**[높음] M-2. 보상값 — Cc 1.5 µF는 과대합니다**
- 문제: FB 분압비가 0.40이라 $R_c$가 549 Ω으로 작고, zero를 181 Hz에 맞추느라 $C_c$가 µF급이 되었습니다. EA 출력 전류는 수십~100 µA급이므로 COMP 노드 slew가 수십 V/s 수준입니다. 그 결과 대신호 과도에서 COMP가 늦게 따라갑니다.
  - 기동 시 soft-start(10.9 ms) 후 overshoot
  - staging 전환, hiccup 복귀 지연
- 조치:
  - zero를 약 $f_c/4$ = 1 kHz로 올리고 $C_c$ ≈ 270~330 nF로 하십시오. 이 경우에도 PM은 약 70° 이상입니다.
  - 약 1 µF의 $C_c$는 SIMPLIS에서 기동 과도를 반드시 확인하십시오.
- 기타 확인 결과:
  - $R_c$ 식은 buck CMC 기준입니다. boost에서는 전류 이득이 $(1-D)$배로 줄어 $f_c$ ≈ 2.6 kHz가 되며, RHP zero 24.6 kHz 대비 오히려 안전합니다.
  - 부하를 4 Ω 저항으로 근사한 것은 타당합니다. Seebeck 성분은 열 시정수(수 초)의 느린 성분이라 loop 대역에서는 전기 저항만 보입니다. 다만 고온에서 R이 약 +20%(3.6~5 Ω) 변하므로 sweep에 넣으십시오.

**[중간] M-3. 인덕터 포화와 전류 한계**
- 문제: cycle-by-cycle 한계 최대값 22 A가 $I_{sat}$ 15 A보다 큽니다.
- 정상 상태에서는 문제가 덜합니다. ISNS 평균 제한(출력 최대 7.1 A)이 boost 18 V에서 인덕터 전류를 평균 약 11.6 A + ripple ≈ 12.7 A로 묶고, OC comparator가 6.0 A에서 먼저 동작하기 때문입니다.
- 남는 위험은 기동·과도 순간입니다.
- 조치: soft saturation(분말 코어)을 유지하고 사양을 다음 둘 중 하나로 하십시오.
  - **L(22 A) ≥ 50%**
  - $I_{sat}$(30%) ≥ 18 A
- 코어 열화(유기 binder)가 없는 합금 분말 코어를 지정하십시오.

**[중간] M-4. V_SET 최소 2.0 V의 열적 의미**
- 문제: "최소 출력 = 1~2 W"는 **전기 입력** 기준입니다. ΔT ≈ 0일 때 0.5 A로도 2S HP-127은 $Q_c$ ≈ 2(S·I·T − ½I²R) ≈ **약 15 W를 흡열**합니다(저전류일수록 COP가 높음).
- 근거: DAC Hi-Z 상태에서 EN이 high로 남아 있으면 겨울에 glycol을 과냉하고 heater와 맞서게 됩니다.
- 보호: watchdog, 결빙 2 °C, 겨울 밸브 격리로 막히므로 안전 문제는 아닙니다.
- 조치: 문서 표현을 바로잡고, "TEC 미사용 시에는 반드시 EN low"를 펌웨어 규칙으로 명시하십시오.
- ΔT가 클 때(Seebeck 약 4 V > 2.0 V)는 DCM이라 전류가 흐르지 않음을 확인했습니다.

**[낮음] M-5. 모듈 전원과 기준**
- 모듈 3.3 V LDO는 **입력 정격 ≥ 60 V**로 하십시오(TVS clamp 53 V 과도 대비).
- INA240의 REF는 별도 분압 대신 **REF1 → VS, REF2 → GND**(내부 mid-supply)로 연결하면 ratiometric이 자동으로 성립합니다. comparator 임계도 같은 VS 분압에서 만드십시오.
- BIAS를 V_OUT에 연결하면 fallback에서 V_OUT(25.6 V)이 VIN보다 높아져 이득이 없습니다(VCC LDO 손실 약 0.4 W). 커넥터로 **12 V 레일을 BIAS에 공급**하면 손실이 약 0.1 W로 줄고 Seebeck과도 무관해집니다.
- 출력 polymer 35 V는 OVP 30 V 기준 86%입니다. ripple 전류 정격(boost 최악 약 3.7 A rms, 2개 분담)을 확인하십시오.

**[낮음] M-6. 블록도 v4**
- DETAIL_01 v1.2·DETAIL_02와 대부분 일치합니다(LM5175, 2.0 V, OC 6 A, TCO 75 °C, 모듈 load switch, 4영역 절연).
- 수정할 점:
  - 모듈 A 칸에 "hot 블록 TCO → load switch"가 빠졌습니다(B에만 있음).
  - EZO 링크가 ARCH 본문에서는 절연 UART, 블록도에서는 절연 I²C ×4로 서로 다릅니다. 한쪽으로 통일하십시오.
  - M-2를 반영하면 Cc 값을 갱신하십시오.

## 확인 결과 이상 없음
- **② 운전점 표와 L 15 µH 선정 근거**: buck 기준 17.5 µH와 boost 기준 10.3 µH 사이
- **③ 2차 LC 삭제**: ripple 0.2~0.5%를 재현했고, COP 영향은 $(\Delta I/I)^2$ 수준이라 무시 가능합니다. 판단이 타당합니다.
- **⑤ 역급전 경로 없음**: body diode 방향, buck mode에서 Q4 상시 on + DCM의 Q2 차단, boost mode에서 Q4 DCM 차단, EN low 시 전 FET off를 확인했습니다. 단 LM5175 buck-boost 전이 구간의 DCM은 T8에서 확인하십시오.
- **⑥ INA240A1 임계**: −0.2 A → 1.618 V, 6 A → 2.61 V. 오차 ±5 mV 대비 여유 32 mV로 충분합니다.
- **⑦ 열**: 최악 약 4~5 W(스위칭 약 0.5 W, VCC LDO 약 0.4 W, 코어 포함)는 합리적입니다. 정상 약 1 W이고 fallback은 단시간입니다.
- **TCO 75 °C ±3 °C와 전기 trip 70 °C**: 공차를 넣어도 순서가 유지되고, fallback $T_h$ 62 °C 대비 여유가 있습니다.
- **FB 저항 open**: 독립 OVP가 차단합니다.
