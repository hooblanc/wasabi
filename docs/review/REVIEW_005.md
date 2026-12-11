# REVIEW_005 — Baseline v1.4 / 도면 v9 / PARTS_SELECTION_v1 / parts_tec.py 검토 (2026-12-10)
검증: review/check8.py, v9.png

## 판정: **Conditional Go** — radiator, cold plate, coil, 블록, QD 선정을 진행하십시오
- 진행 전 해결할 것: E-1(양액측 QD 재질), E-2(TE datasheet 확보와 전압 여유)
- 나머지는 선정 과정에서 반영하면 됩니다.

## A. REVIEW_004 해소 여부

| 항목 | 판정 | 비고 |
|---|---|---|
| D-1 coil | **해소** | 코팅 HVAC형, QD 탈착, PC radiator 금지 |
| D-2 공기 냉각 단일 고장점 | **해소** | 공용 pump, 조명 소등. 잔여 위험은 E-8 |
| D-3 금속 | **부분** | §7은 Cu/황동 통일이나 §5.1에 "Cu 또는 Al"이 남아 있음 |
| D-4 도면 | **해소** | v9에 bypass, 비례 밸브, bleed, glycol pump 위치 정합. 신규 문제는 E-5 |
| D-5 응결수 | **해소(개념)** | 신규 위험은 E-5·E-6 |
| D-6 UA 사양 | **해소** | ≥ 12 필수 / 20 목표 |
| D-7 겨울 야간 가열 | **해소** | |
| D-8 배기 덕트 | **해소** | 단열·경사 |

## B. parts_tec.py 검증

- **유도식**: $S=V_{max}/T_h$, $R=(T_h-\Delta T_{max})V_{max}/(I_{max}T_h)$, $K=(T_h-\Delta T_{max})V_{max}I_{max}/(2T_h\Delta T_{max})$는 표준 관계식이며 맞습니다.
- **기준 온도 문제**
  - 문서는 "27 °C 기준인 TE 쪽이 보수적일 수 있다"고 했지만 근거가 약합니다.
  - TE Technology는 같은 모듈을 27 °C와 50 °C 두 열로 표기합니다. 예를 들어 TE-31-1.4-2.5는 $V_{max}$ 4.0 → 4.4 V, $\Delta T_{max}$ 72 → 81 °C, $I_{max}$는 동일합니다 ([TE datasheet](https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/38/TE_2D00_31_2D00_1.4_2D00_2.5.pdf)).
  - 같은 비율을 HP-127에 적용해 50 °C 기준으로 다시 유도했습니다($V_{max}$ 18.4 V, $\Delta T_{max}$ 81~83 °C).

| 조건 | 38 °C 총전력 | 40 °C 총전력 | 단일 string(40 °C, LED 소등) |
|---|---|---|---|
| HP-127, $\Delta T_{max}$ 83 °C | 120 W | 128 W | 19.9 V |
| HP-127, $\Delta T_{max}$ 81 °C (보수적) | 126 W | 135 W | 20.6 V |
| HP-127, $\Delta T_{max}$ 81 °C, Rh 0.10 | | | **22.1 V** |

  - Z는 2.76~2.88e-3/K로, 6 A급 범용품(2.44e-3)보다 약 15% 높습니다.
  - → **1순위 결론은 유지됩니다.** 다만 단일 string의 전압 여유가 0.7~2.9 V뿐입니다(E-2).
- **부품 확인**: HP-127-1.4-1.5-74라는 품번과 사양은 공개 자료에서 확인하지 못했습니다. 제조사 datasheet(Th 50 °C 성능 곡선)를 직접 받아야 합니다.
- **CP14,127,045 예비 후보**: 단일 string 18.5~20.5 V로 전압 여유는 더 큽니다. 정상 운전 전력은 약 +35 W입니다.

## C. 지적 사항 (심각도순)

**[높음] E-1. 양액측 QD를 "황동"으로 정했습니다**
- 문제: 황동은 Cu-Zn 합금이므로 §7의 Cu 접액 금지에 위배됩니다. Cu 이온은 약 0.1 ppm 수준에서도 뿌리 독성을 일으킵니다.
- 조치: 양액측 QD는 PP, PVDF, acetal(POM) 또는 316SS 무누수형(CPC 계열 등)으로 하십시오. 황동은 glycol과 hot loop에만 씁니다.

**[높음] E-2. 단일 string fallback의 전압 여유가 부족합니다**
- 근거:
  - 계산상 string 전압은 19.9~22.1 V입니다.
  - 여기서 배선, 커넥터, shunt, FET 강하(0.3~0.6 V)를 빼야 합니다.
  - TEC 저항은 운전 중 온도가 오르면 증가합니다.
- 조치(택1):
  - TEC 전용 boost-buck을 씁니다.
  - 어댑터 출력을 26~28 V로 조정합니다.
  - 또는 fallback 목표를 수온 15.5 °C / 공기 17 °C로 완화하고 실측합니다.

**[중간] E-3. 공용 pump Topsflo TL-B10**
- 수명: 20,000 h를 2년 연속(17,520 h)과 비교하는 방식은 MTTF/L10 정의를 확인해야 합니다. 3대가 연속 운전하므로 2년 안에 최소 1대가 고장날 확률이 높습니다.
- 과대 사양: 7~12 L/min급을 1~2 L/min으로 돌리면 sensorless BLDC가 저속에서 불안정할 수 있습니다.
- 전원 불일치: 24 V 모델인데 power tree는 pump를 12 V buck에 연결합니다.
- MISC 20 W 전제: pump 3대 합이 저속에서 6~8 W 이하여야 합니다.
- 양액 pump 흡입에 strainer가 필요합니다(자갈 미립자, 뿌리).
- 대안: MTBF 50,000 h급 세라믹 베어링 pump(예: Laing D5/DDC 계열, 12 V, PWM)를 검토하십시오. 단 양액 접액 재질(PPS, EPDM)과 식품 등급 인증 여부를 확인해야 합니다.

**[중간] E-4. NF-A12x25를 젖은 coil에 쓰는 것**
- 문제: IP 등급이 없고 기판 코팅도 없습니다. RH 90~95% 환경에서 응결 비말을 맞으면 부식됩니다.
- 조치:
  - coil fan은 IP67 산업용(예: Noctua NF-F12 industrialPPC-2000 IP67, 정압 3.94 mmH₂O)으로 하십시오.
  - **push 배치(coil 상류 건조측)**로 두십시오.
  - 5개를 같은 기종으로 맞출지는 소음(radiator)과 내습성 사이에서 판단하십시오.

**[중간] E-5. 증발 tray 배치 (도면 v9)**
- tray(6)가 bay 중간 높이에 있어 **TEC cartridge(11) 바로 위**입니다. cartridge를 들어 올리는 동선과 겹치고, 넘치면 QD와 cartridge 위로 물이 떨어집니다.
- 조치:
  - tray를 bay 하단, 배수 받침 바로 위로 옮기고 radiator 출구 기류에 두십시오.
  - 넘침은 전용 관으로 받침에 보내십시오.
  - 칸막이를 관통하는 응결수 관에는 trap 또는 check 밸브를 두어 공기 누설을 막으십시오.

**[중간] E-6. 증발 tray의 운전 위험**
- **wick 오염**: coil drain pan의 포자와 biofilm이 wick으로 옮겨가 bay에 곰팡이와 악취가 생깁니다. wick 교체 주기를 3~6개월로 단축하고, 건조 운전 주기를 두십시오.
- **증발 능력**: 300 g/day에는 45 °C 배기 기준으로 wick 면적 약 0.03 m² 이상이 필요합니다. radiator fan이 저속이면 증발도 줄어드므로, tray 수위 상승 시 fan 최소 속도를 올리는 연동이 필요합니다.
- **겨울**: damper가 닫혀 증발하지 않습니다. 응결은 거의 없지만, 남은 물이 얼 수 있으니 가을에 tray를 비우는 절차를 두십시오.

**[낮음] E-7. 문서 잔재**
- §5.1에 "Cu 또는 Al"이 남아 있습니다.
- D28의 "UA ≥ 20, Cu/Al fin 허용"이 대체(superseded) 표시 없이 남아 있습니다.

**[낮음] E-8. glycol loop 상실 시 공기 온도**
- 근거: 38 °C에서 조명과 환기를 끄면, 화분(약 1 W/K) 냉각만으로 공기가 약 24~25 °C에서 평형합니다.
- 조치: "환기 정지"를 정책에 추가하고, 예비 pump 교체 목표를 24 h 이내로 명시하십시오.

## D. 다음 선정 조건
1. TE datasheet(Th 50 °C 곡선)와 국내 조달 경로를 확보하고, E-2 대책을 확정합니다.
2. **Cold plate·블록**: TEC 4개(80×80 mm) 평탄도 ≤ 0.05 mm, 압착 하중 사양, Ti 관–Cu 블록 접합(납땜 또는 압입)의 열저항 실측 계획
3. **Radiator**: Cu/황동, 30 dB(A) fan 속도에서 cold plate 포함 Rh ≤ 0.08 K/W
4. **Coil**: 젖은 상태 UA 데이터를 제공하는 제조사, 코팅 fin, FPI ≤ 14
5. **QD**: glycol·hot loop는 황동 무누수형, 양액측은 수지 또는 316SS (E-1)

## E. 확인 결과 이상 없음
- 유도식, 후보 5종 재현, 6 A급의 fallback 전압 탈락 판정
- 도면 v9: bypass 점선, 비례 밸브, bleed 밸브, glycol pump(냉수 구역), 배기 덕트 경사가 본문과 일치
- 증발 tray의 열 수지: 소요 약 8 W ≪ 배기 약 150 W
