# 부품 선정 1차 (PARTS_SELECTION v1) — 2026-12-10

기준: DESIGN_BASELINE v1.4, REVIEW_004 Go 조건. 계산: `parts_tec.py`

## 1. TEC (Go 조건 1)

datasheet 최대값(Vmax, Imax, ΔTmax)에서 모듈 파라미터를 유도해 운전 정책점에서 계산 (Rh 0.08, UA_coil 20, string = 2직렬, 22.8 V 제한).

| 후보 | 38 °C (수온 13 / 공기 15) | 40 °C (수온 15 / 공기 16) | 40 °C 단일 string, 조명 소등 | 판정 |
|---|---|---|---|---|
| TEC1-12706 (범용 6 A) | TEC 100 W, 총 148 W, 16.8 V | 111 W, 총 159 W | **실패 (전압 한계)** | 탈락 |
| Laird PT6-12-F2-4040 (6 A) | 100 W, 총 148 W | 111 W, 총 160 W | **실패 (전압 한계)** | 탈락 |
| Laird CP14,127,045 (8.5 A) | 111 W, 총 159 W, 15.1 V | 123 W, 총 173 W | 90 W, 4.86 A, 18.5 V **통과** | 예비 후보 |
| **TE Technology HP-127-1.4-1.5-74** | **75 W, 총 121 W, 14.5 V** | **81 W, 총 128 W** | **69 W, 3.65 A, 18.9 V 통과** | **1순위** |
| TE Technology HP-199-1.4-1.15 (199 couples) | 135 W, 총 186 W, 21.9 V | 실패 (전압 한계) | 실패 | 탈락 |

- 6 A급 범용 모듈은 정상 운전은 되지만 **단일 string fallback(REVIEW_003·004 조건)을 만족하지 못함**
- HP-127-1.4-1.5-74는 고성능 소재(ΔTmax 74 °C @ 27 °C)로 COP가 가장 높고 fallback도 통과
- 주의: 파라미터 기준 온도가 다름(Laird 50 °C, TE 27 °C). 상수 파라미터 모델이라 TE 쪽이 오히려 보수적일 가능성이 있으나, **제조사 성능 곡선(Th 50 °C)으로 재확인 필요**. 국내 조달 경로(해외 직구/대리점) 확인 필요

## 2. 공용 pump (Go 조건 4)

| 후보 | 사양 | 판정 |
|---|---|---|
| Topsflo TL-B10 (24 V BLDC, magnetic drive) | 7~12 L/min, 양정 3~8 m, food grade, PWM/5 V 속도 제어, 수명 20,000 h | **1순위 (조건부)** |

- 3개 loop(양액·glycol·hot) 공용 가능, food grade로 양액 접액 OK
- **수명 여유 부족**: 2년 연속 = 17,520 h vs 정격 20,000 h → **18개월 예방 교체** 정책 또는 ≥ 30,000 h 대안 탐색
- 필요 유량 1~2 L/min 대비 과대 → 속도 제어로 저속 운전(소음·수명 유리)
- 양정은 Ti serpentine Re > 4000 조건 확정 후 재확인

## 3. Fan (radiator 3 + 공기 coil 2, 공용)

| 후보 | 사양 | 판정 |
|---|---|---|
| Noctua NF-A12x25 PWM | 0~2000 rpm(20% PWM 460 rpm), 최대 22.6 dB(A), 102.1 m³/h, 2.34 mmH₂O, 최대 1.68 W, 보증 6년 | **1순위** |

- 5개 동일 기종 → 예비 1개 공용
- 공기 coil fan은 젖은 환경 → 방습 등급 확인 필요(대안: IP 등급 산업용 fan)

## 4. 미확정 (다음 조사)

| 항목 | 요구 | 상태 |
|---|---|---|
| 360 mm radiator (Cu/황동) | 30 dB(A) fan 속도에서 cold plate 포함 Rh ≤ 0.08 K/W | 제품 데이터 조사 필요 |
| Hot-side cold plate | 80 × 80 mm 이상 전면 접촉 (TEC 2 × 2) | 맞춤 또는 대형 cold plate 조사 |
| 공기 coil | 코팅 fin HVAC 증발기형, 젖은 UA ≥ 12 W/K, QD 탈착, Cu/황동 | 소형 HVAC coil 제조사 조사 |
| Dual-circuit 냉각 블록 | Ti 관(양액) + Cu 채널(glycol) | 맞춤 제작 필요 |
| QD (무누수) | 황동, glycol·양액 각각 | 조사 필요 |
