# 부품 선정 3차 (PARTS_SELECTION v3) — 2026-12-10

기준: DESIGN_BASELINE v1.6, REVIEW_006 (Go). v2 대비 변경: TEC driver를 LM5176으로 확정 (D48), pump는 bench 비교 후 확정 (D49).

## 1. TEC (v1 유지)
- 1순위 TE Technology HP-127-1.4-1.5-74 (50 °C 기준 재유도해도 1순위 유지, REVIEW_005 B). **제조사 datasheet(Th 50 °C 곡선)·국내 조달 경로 확보 필요**
- 예비 Laird CP14,127,045 (단일 string 전압 여유 큼, 정상 전력 약 +35 W)

## 2. TEC string driver (D48 확정)

| 후보 | 근거 | 판정 |
|---|---|---|
| **TI LM5176** | 4-switch buck-boost, 입력 4.2~55 V, **출력 0.8~55 V**, TI 앱노트 "Bidirectional TEC Driver Design for 40-W TEC" | **확정** — 출력 하한이 낮아 저전류 연속 운전 가능 (on/off cycling 최소화) |
| TI LM5177 | 출력 하한 3.3 V, 평균 전류 limiter | 탈락 — 저부하 시 최소 냉각량 string당 10~15 W로 cycling 유발 (REVIEW_006 F-1), 전류 지령 동적 입력 미확인 (F-2) |

- 구조: LM5176 CV 운전 + STM32G4 출력 전압 지령, INA240 전류 측정으로 바깥 전류 loop(약 1 kHz), LM5176 전류 제한은 HW 과전류 보호
- string당 1개, 출력 0.8~28 V, 최대 6 A. 저부하에서는 string staging(1 string 운전, 매일 교대)

## 3. 공용 pump (재검토, E-3)

| 후보 | 수명 | 접액 재질 | 비고 |
|---|---|---|---|
| Topsflo TL-B10 (24 V) | 20,000 h (연속) | food grade 인증 | 2년 연속에 여유 부족, 저속 안정성 확인 필요 |
| **Laing D5 계열 PWM (8~24 V)** | **MTBF 50,000 h** | SS, PPS-GF40, EPDM, 알루미나 세라믹, carbon (top은 acetal/POM 선택, **황동 housing 금지**) | **1순위 후보**. PWM 800~4800 rpm. 식품 등급 인증은 없음 → 접액 재질 기준으로 판단 |

- D5는 최대 23 W, 저속에서도 대당 약 3~5 W 추정 → MISC 28 W로 상향 반영 (D49)
- D5는 비자흡식·기포에 약함 → flooded suction, air stone baffle
- **확정 방법: D5와 TL-B10 각 1대 bench 비교** (유량·양정·저속 전력·소음·저속 기동)
- 양액 pump 흡입 strainer 필수

## 4. Fan

| 용도 | 후보 | 근거 |
|---|---|---|
| Radiator 3개 | Noctua NF-A12x25 PWM | 최대 2000 rpm 22.6 dB(A), 20% PWM 460 rpm |
| **공기 coil 2개 (젖은 환경)** | **Noctua NF-F12 industrialPPC-24V-2000 SP IP67 PWM** | 24 V, 0~2000 rpm, 최대 29.7 dB(A), 3.94 mmH₂O, IP67(모터·PCB 수지 몰딩), MTTF > 150,000 h. 24 V bus 직결 가능 |

## 5. 360 mm radiator (신규)

- REVIEW_006 추정: 저풍량형 30 mm Cu 360은 1000~1300 rpm에서 물–공기 약 15~25 W/K, cold plate·TIM 포함 **Rh ≈ 0.06~0.09 K/W** (1000 rpm 이상이면 달성 가능, 800 rpm 이하 미달 가능)
- 저풍량 최적화 30 mm급 Cu/황동 radiator 후보: Hardware Labs Black Ice Nemesis GTS 360, XSPC TX360, Bitspower Leviathan SF 360 (리뷰상 저속 fan 성능 우수)
- 참고: Alphacool Core Ocean T38 360 AIO는 fan 최대 속도(2510 rpm, 46.7 dB(A))에서도 평균 열저항 약 0.063 °C/W → **저소음 속도에서 cold plate 포함 Rh ≤ 0.08 K/W는 빠듯함**. 시제품 실측 1순위 유지, 미달 시 radiator 2개(360 + 240) 또는 fan 속도·소음 목표 재조정
- Hot loop 냉각수: PG 30% + inhibitor, Cu/황동 계열

## 6. QD (E-1 반영)

| loop | 후보 | 재질 |
|---|---|---|
| **양액** | **CPC ChemQuik CQH** 또는 CPC high-flow non-spill PP | PP 또는 PVDF 본체, PEEK spring, FKM/FFKM 또는 EPDM O-ring (비금속 유로) |
| glycol, hot loop | CPC Everis LQ 계열 | 크롬 도금 황동, 액체냉각 전용 non-spill |

## 7. 공기 coil (D35)

- 소형 맞춤 HVAC coil 제조사 대상(Cu 관 + **Cu fin** + 친수/epoxy 코팅 가능 업체). 해외 다수 확인, **국내 HVAC coil 제작 업체 소량 맞춤 견적이 현실적**
- 사양 요청서: 면적 약 120 × 240 mm급, FPI 6~14, Cu 관·Cu fin(금속 통일), 친수·epoxy 코팅, glycol PG 30%, 젖은 상태 UA ≥ 12 W/K(목표 20) 데이터 제공, QD 접속

## 8. 남은 확인 항목
1. TE Technology datasheet·견적, 국내 조달
2. D5 vs TL-B10 최종(전력·수명·양액 재질), 저속 실측
3. Radiator Rh 실측 계획 (시제품 1순위)
4. 공기 coil 국내 맞춤 견적
5. Dual-circuit 냉각 블록 맞춤 제작(Ti 관 + Cu 블록, 평탄도 ≤ 0.05 mm, 압착 하중)
