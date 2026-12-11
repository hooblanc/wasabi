# REVIEW_006 — Baseline v1.5 / 도면 v10 / PARTS_SELECTION_v2 검토 (2026-12-10)
검증: v10.png, TI LM5177 제품 페이지, 공개 radiator 리뷰 (수치 표는 비텍스트라 추정치를 사용)

## 판정: **Go** — 맞춤 부품 견적과 시제품 실측 계획으로 진행하십시오
- 치명·높음 등급의 설계 결함은 남아 있지 않습니다.
- F-1·F-2는 회로 설계 착수 전에, F-3은 pump 확정 전에 결정하면 됩니다.

## A. REVIEW_005 해소 여부

| 항목 | 판정 | 비고 |
|---|---|---|
| E-1 양액 QD | **해소** | PP/PVDF, 황동은 glycol·hot loop만 |
| E-2 전압 여유 | **해소** | buck-boost 0~28 V. 단 저전압 영역 문제 신규 (F-1) |
| E-3 pump | **부분** | D5 / TL-B10 미확정, 저속 전력 미실측 (F-3) |
| E-4 coil fan | **해소** | IP67, push 배치. power tree 불일치 (F-6) |
| E-5 tray 배치 | **해소** | v10에서 bay 하단, cartridge 인출 동선 밖. 기류는 F-4 |
| E-6 tray 운전 | **해소** | wick 3~6개월, 가을 비우기, fan 연동 |
| E-7 문서 잔재 | **해소** | |
| E-8 환기 정지·24 h | **해소** | |

- 도면 v10은 strainer, trap, tray 위치, buck-boost 표기가 본문과 일치합니다.

## B. PARTS_SELECTION_v2 검증

**LM5177**
- [TI 제품 페이지](https://www.ti.com/product/LM5177)에서 Vin 3.5~60 V, **Vout 3.3~60 V**, 평균 입출력 전류 monitor/limiter, CC/CV, bidirectional을 확인했습니다.
- 다만 "PWM/analog 입력"이 명시된 것은 **출력 전압 tracking**입니다. 전류 한계를 동적으로 지령할 수 있는지는 확인되지 않습니다.
- → 권장 구조:
  - LM5177은 **CV + 동적 Vout tracking**으로 운전합니다.
  - STM32G4가 INA240으로 전류를 측정해 바깥 전류 loop를 돕니다. TEC의 열 시정수는 수 초이므로 1 kHz급으로 충분합니다.
  - LM5177 내장 limiter는 하드웨어 과전류 보호로 사용합니다.

**저전압 영역 (0~3.3 V)**
- 출력 하한 3.3 V이면 HP-127 2S string의 최소 전류는 약 0.65 A이고, 이때 최소 냉각량은 **string당 약 10~15 W**입니다.
- 봄·가을이나 외기가 수온에 가까울 때(Q < 10 W)는 on/off cycling이 발생합니다(F-1).

**D5를 양액에 사용하는 것**
- 접액 재질(PPS, 세라믹, EPDM, SS, POM top)은 양액에 화학적으로 무리가 없습니다. 식품 인증이 없다는 점은 재질 근거로 수용 가능합니다.
- 다만 D5는 **비자흡식이고 공기 흡입에 약합니다**(F-3).

**Radiator Rh (추정)**
- 저풍량형 30 mm Cu 360은 약 1000~1300 rpm에서 대략 15~25 W/K(물–공기)입니다. 이는 공개 리뷰의 일반 범위에 근거한 추정치입니다. [xtremerigs GTS 360](https://xtremerigs.net/2015/02/11/hardwarelabs-nemesis-360-gts-radiator-review/4)·[TechPowerUp Leviathan SF360](https://techpowerup.com/review/bitspower-leviathan-sf360/5.html)은 수치를 그래프로만 제공합니다.
- 구성별 열저항 추정:
  - $R_{rad}$ 0.04~0.067 K/W
  - cold plate(80×80 mm, Cu microfin) 0.01~0.02 K/W
  - TIM 약 0.005 K/W
  - 냉각수 온도 상승 약 0.007 K/W
- → **Rh ≈ 0.06~0.09 K/W**: 1000 rpm 이상이면 달성 가능하고, 800 rpm 이하는 미달 가능성이 있습니다.
- AIO T38의 0.063은 CPU 다이 기준 값이라 직접 비교하면 안 됩니다. 문서의 "빠듯함" 판단은 보수적인 편입니다.

**QD**
- 재질 선택은 맞습니다.
- 확인 필요: ChemQuik 계열은 "shut-off" 형이 기본입니다. **non-spill(무누수) 등급**의 PP/PVDF 모델이 있는지 확인해야 합니다. 일반 shut-off는 분리할 때 수 mL가 샙니다.

## C. 지적 사항 (심각도순)

**[중간] F-1. 최소 냉각량 때문에 저부하에서 TEC가 on/off cycling합니다**
- 문제: 열 cycling은 TEC 수명을 줄이는 주원인입니다.
- 조치:
  - **string staging**을 적용합니다. Q < 25 W에서는 1 string만 운전하고, 운전 string을 매일 교대합니다.
  - 정지 판단에 hysteresis와 최소 on/off 시간을 둡니다.
  - 또는 출력 하한이 0.8 V인 LM5176으로 바꾸고, TI TEC 앱노트를 활용합니다.

**[중간] F-2. LM5177의 전류 지령 방식이 미확정입니다**
- 조치: 위 B의 CV + MCU 전류 loop 구조를 기준안으로 문서화하십시오. 하드웨어 보호는 MCU와 독립된 경로로 유지합니다.

**[중간] F-3. D5의 흡입 조건과 저속 전력**
- 흡입 조건:
  - pump를 탱크 최저 수위보다 아래에 두어 흡입측이 항상 잠기게(flooded suction) 해야 합니다.
  - air stone 기포가 흡입구로 들어가지 않도록 baffle을 두고 흡입구와 거리를 띄우십시오.
- 저속 전력: D5는 최저 속도에서도 대당 약 3~5 W로 추정되며, 3대면 9~15 W입니다. MISC는 약 25~28 W로 다시 잡으십시오. HP-127 기준 총전력은 여전히 150 W 미만입니다.
- 결정 방법: D5와 TL-B10을 각 1대 구매해 bench에서 비교한 뒤 확정하십시오(유량·양정·전력·소음·저속 기동).

**[중간] F-4. 증발 tray가 radiator 출구 기류 밖에 있을 수 있습니다**
- 문제: v10에서 tray는 bay 바닥 가운데에 있고, radiator 토출은 중·상부에서 위로 흐릅니다. 바닥은 기류가 정체되는 구역일 수 있습니다.
- 조치: 토출 일부를 tray로 돌리는 deflector를 두거나 소형 fan을 추가하고, 시제품에서 증발량을 실측하십시오.

**[낮음] F-5. trap이 겨울에 마릅니다**
- 문제: 겨울에는 응결수가 생기지 않아 trap이 마르고, 챔버의 부압 때문에 bay 공기가 들어옵니다.
- 조치: duckbill check 밸브를 병용하십시오.

**[낮음] F-6. power tree 불일치**
- 선정한 coil fan은 24 V 모델인데 §6은 12 V buck에 연결합니다. 둘 중 하나로 통일하십시오.

**[낮음] F-7. 맞춤 coil의 UA 데이터 확보**
- 소량 맞춤 업체는 젖은 상태 UA 시험 데이터를 제공하기 어렵습니다. 자체 시험 rig(glycol 온도·유량, 공기 입출구 온습도)를 계획하십시오.

## D. 시제품 측정 우선순위
1. **Rh**: TEC hot면–외기 열저항을 fan rpm과 소음(1 m dB(A)) 함수로 측정
2. **Rc 분해**: TIM, glycol 채널, Ti 양액 채널. 유량과 Re에 따른 변화 포함
3. **TEC 실특성**: Th 50 °C에서 V–I–ΔT를 측정해 S/R/K와 Z 검증
4. **$UA_{coil}$**: 건조·습윤 상태, fan 속도별. SHR과 응결량 포함
5. **외피 UA**: 챔버와 냉수 구역 각각(heater step / coast-down), bay 온도 상승, 환기량(CO₂ decay)
6. **고장 시나리오**: 40 °C 환경에서 단일 string fallback, glycol pump 정지 시 공기 온도 추이, 정전 시 수온 상승 속도
7. **보호 응답**: hot-loop pump 정지 시 1 s 차단, heater interlock, 누수·넘침 경보
8. **driver**: 3.3 V 하한에서의 최소 Q, ripple, string staging 전환
9. **pump**: 저속 전력·유량·양정, 기포 흡입 내성
10. **증발 tray**: 증발량(여름 조건), wick 오염 추세
11. **소음**: 정책 표의 각 운전점별

## E. 확인 결과 이상 없음
- 양액 QD 수지 / glycol QD 크롬 도금 황동 분리, PEEK spring·EPDM/FKM 적합
- IP67 iPPC fan(MTTF > 150,000 h)과 push 배치
- buck-boost로 단일 string 22.1 V + 강하분 여유 확보
- v10 도면과 본문 일치 (strainer, trap, tray 위치, cartridge 인출 동선)
