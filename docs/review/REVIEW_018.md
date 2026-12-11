# REVIEW_018 — TEC driver 모듈 회로도 rev A 검토 (2026-12-12)

- 대상: hw/build_tec_module.py, tec_module.kicad_sch / .net / BOM, 그리고 문서 ARCH v3.7, DETAIL_02 v1.2 §9, DETAIL_01 v1.5, bd_v6_p4 (작업 트리, 미커밋 상태)
- 검증 방법: KiCad 표준 라이브러리(/usr/share/kicad)의 **심볼 pin 정의와 footprint pad 번호를 직접 대조**했습니다. 임계값은 저항값으로 다시 계산했습니다.
- 표기:
  - **[필수]** 착수 전 반드시 반영
  - **[권장]** 반영 권장
  - **[참고]** 참고
  - **◆** 회로도 또는 footprint 수정 필요
  - **(확인 필요)** datasheet로 확정해야 하는 항목

## 판정: **No-Go (PCB 단계)** — T-1·T-2를 고치기 전에는 layout을 시작하지 마십시오. 회로 개념(R-1~R-4, S-5 반영)은 타당합니다.

## 지적 사항

**T-1 [필수] ◆ Q1~Q4 심볼과 footprint의 pad 번호가 불일치합니다 — PCB에서 S-D가 단락되고 gate가 떠 있게 됩니다**
- 문제:
  - 심볼 `Transistor_FET:CSD18563Q5A`는 pin 1·2·3 = S, 4 = G, 5 = D입니다(기본 footprint는 `TDSON-8-1`, pad 1~4 + 5).
  - 그런데 지정한 `Package_SON:VSONP-8-1EP_5x6_P1.27mm`은 **pad "1" ×3(S), "2" ×1(G), "3" ×5(D + EP)**로 번호가 매겨져 있습니다.
- 결과:
  - 심볼 pin 2(S)가 **gate pad**에, pin 3(S)가 **drain pad 전체**에 연결됩니다.
  - G와 D는 pad가 없어 미연결이 됩니다.
  - ERC와 "netlist 100% 일치" 검사는 심볼 수준이라 이 문제를 잡지 못합니다.
- 수정안:
  - footprint를 심볼 번호 체계와 맞추십시오. TDSON-8-1을 쓰려면 CSD18563Q5A(TI DQJ 5×6 SON) 랜드 패턴과 맞는지 확인해야 합니다. 맞지 않으면 3-pin 범용 NMOS 심볼(S, G, D)에 VSONP footprint를 쓰십시오.
  - 생성기에 **모든 부품의 "심볼 pin 집합 = footprint pad 집합" 자동 검사**를 추가하십시오. pad 파일을 파싱하면 됩니다.

**T-2 [필수] ◆ J1 커넥터 — keyed가 아니고, 전류 정격과 PRESENT 구조가 성립하지 않습니다**
- 문제:
  - footprint `PinHeader_2x10_P2.54mm_Vertical`은 **shroud가 없는 핀헤더**라 역삽입이나 한 칸 밀린 삽입을 막지 못합니다. 이 경우 VIN(24 V)이 신호 핀에 걸립니다.
  - 2.54 mm 핀은 모든 핀에 전류가 흐를 때 55 °C에서 3 A/핀을 기대하기 어렵습니다. VIN과 PGND 각 4핀으로는 연속 8.2 A가 빠듯합니다.
  - "핀 18 짧은 핀(last-mate)"과 "GND 먼저 접촉"(ARCH §1)은 일반 헤더로는 구현할 수 없습니다.
- 수정안:
  - **keyed shrouded 헤더**(예: IDC box header, 래치형)나 전원 접점이 있는 board-to-board 커넥터를 쓰십시오.
  - 또는 전원 전용 커넥터(Micro-Fit 등 ≥ 5 A/핀 × 2 + 2)와 신호 헤더로 분리하십시오.
  - PRESENT는 "메인 pull-up → 모듈 GND loop"로 유지하되, last-mate 요구는 문서에서 삭제하십시오. 정비 모드의 LS 무전원 절차로 대체합니다.

**T-3 [필수] ◆ 메인 ADC 범위와 기준을 넘어섭니다**
- 문제 1 — 입력 범위:
  - DETAIL_03에서 STM32 ADC 기준은 VREFBUF 2.5 V이고, 이는 전 채널에 공통입니다.
  - I_SNS는 5 A에서 2.47 V, 6 A에서 2.63 V, 7.1 A에서 2.79 V입니다. 2.5 V를 넘으면 포화됩니다.
  - MOD_NTC는 최대 3.34 V이고, open(약 3.3 V)과 저온 구간을 ADC가 구분하지 못합니다.
- 문제 2 — 기준 오차:
  - I_SNS의 중점은 VS/2 = 3V3_MOD/2입니다. LT3010 출력 공차가 ±1.5~2%이므로 ±25~33 mV, 곧 **±0.16~0.2 A의 오프셋**이 생깁니다. 이는 바깥 전류 loop의 절대값 오차가 됩니다.
- 수정안:
  - 커넥터에 **REF_MOD(3V3_MOD/2 분압 또는 buffer)** 핀을 추가하고, 메인에서 I_SNS − REF_MOD를 차동으로 측정하십시오.
  - I_SNS와 MOD_NTC는 ≤ 2.4 V로 축소하거나, 해당 ADC 인스턴스를 VDDA 기준으로 쓰십시오.
  - 핀이 부족하므로 2×11 이상이 필요합니다(T-2와 함께 정리).

**T-4 [필수] (확인 필요) RT/SYNC 구동 방식**
- 문제:
  - 3.3 V push-pull clock이 100 Ω만 거쳐 RT/SYNC 핀(R10 RT와 공존)에 DC 결합되어 있습니다.
  - LM5175 datasheet의 동기 권장 회로(AC 결합 C의 필요 여부, 펄스 폭과 진폭, RT 대비 허용 범위)를 확인해야 합니다.
  - 특히 **SYNC가 DC로 고착되었을 때(STM32 reset·hang) RT로 복귀하는지**가 중요합니다. DC 결합이면 고착 레벨이 RT 전류를 왜곡해 주파수가 어긋나거나 정지할 수 있습니다.
- 수정안: 권장 회로를 따르고, 기본은 **직렬 C(100 pF~1 nF) + RT 유지**로 하십시오.

**T-5 [권장] NEG 임계값 수치가 문서와 회로에서 다릅니다**
- 근거: R31 10.0 k / R32 9.76 k → TH_NEG = 0.4939 × VS = 1.650 V(VS 3.34 V)입니다. INA240 중점 1.67 V 기준으로 **−0.13 A**에 해당합니다.
- 문서(§9, 블록도)의 "1.614 V / −0.23 A"는 맞지 않습니다. 의도한 값이 −0.2 A라면 R32를 약 9.53 k로 바꾸십시오.
- 같은 방식으로 다시 계산한 OC는 6.04 A, OVP는 30.4 V로 의도와 일치합니다.

**T-6 [권장] ◆ FB1(1812, "6 A") 페라이트에 DC 5 A가 흐릅니다**
- 문제: 직류 바이어스에서 임피던스가 대부분 사라지고 발열합니다(55 °C 환경).
- 수정안: 정격 ≥ 10 A 전원용 bead를 쓰거나, **0 Ω 점퍼(실장) + bead(DNP)**로 바꾸십시오.

**T-7 [권장] ◆ comparator hysteresis (TLV7041 내장 여부 확인 필요)**
- 문제: OVP·OT는 경계에서 FLT_N과 EN이 chatter할 수 있습니다. 메인 latch가 결국 잡아 주지만 모듈이 on/off를 반복할 수 있습니다.
- 수정안: 양귀환 저항(수 MΩ) footprint를 추가하십시오.

**T-8 [권장] ◆ EMI 조정용 footprint**
- gate 직렬 저항(0 Ω) 4개와 SW1·SW2 RC snubber(DNP)를 추가하십시오. 4-switch 구조에서 layout 후 손댈 수 있는 거의 유일한 knob입니다.

**T-9 [참고] V_SET sink의 정밀도**
- MMBT3904의 β(저전류에서 약 40~100)로 인해 $I_C = \alpha I_E$ 오차가 1~2.5%이고 온도 의존성도 있습니다. 바깥 loop가 보정합니다.
- S-5 계단 문제는 Q8 blanking으로 해결되었으므로, gate 전류가 없는 소신호 NMOS로 바꾸면 이 오차도 사라집니다.

**T-10 [참고] 기타**
- **OT 임계**: 계산값 0.216 V는 약 100 °C입니다. polymer cap과 인덕터 수명을 고려하면 90 °C가 적절합니다.
- **D1에 의한 EN 레벨**: D1이 EN을 끌어내리면 약 0.35~0.45 V가 되어, LM5175의 shutdown 임계(약 0.4 V)를 넘어 standby 영역에 들 수 있습니다. 스위칭은 정지하므로 기능상 문제는 없습니다.
- **모듈 무전원 시 MOD_NTC**: 약 0 V가 되어 "고온·단락"으로 보입니다. 메인 판정은 모듈 전원 상태로 자격화해야 합니다(메모 6 보완).

**T-11 [권장] 문서 모순 (회로도 기준으로 정리)**
- ARCH §4의 "TEC 모듈 PGOOD·OVP·PRESENT 이상 → 상태선"과 §5-1의 GPIO "모듈 PRESENT·PGOOD·OVP·TCO 8"은 실제 커넥터(MOD_OK 집계 + PRESENT)와 맞지 않습니다. 메인 측 GPIO는 MOD_OK ×2, PRESENT ×2, LS PGD ×2입니다.
- ARCH §1의 "GND 먼저 접촉"과 DETAIL_02 §9의 "2×10 keyed"는 실제 footprint와 다릅니다(T-2).
- DETAIL_02 §9의 NEG 값(T-5).
- BASELINE D71·D72(DO galvanic 유지, air check valve, air pump 상시 운전, DO 경보)는 모듈 회로와 무관하며 모순이 없습니다. 다만 air pump 상시 운전은 MISC 전력과 소음 할당(air pump 흡음 함)에 이미 반영되어 있는지 확인하십시오.

## 확인 필요 (datasheet)
- LM5175 관련
  - **MODE 49.9 kΩ** = DCM + hiccup인지(MODE 저항 표)
  - **DITH → AGND**로 dither가 비활성화되는지
  - **VISNS → VIN 직결**이 허용되는지(RC 권장 여부)
  - **VOSNS를 shunt 뒤(VOUT)에 연결**하는 것이 허용되는지(8 mΩ 강하 ≤ 40 mV라 실질 영향은 작음)
  - EN 임계와 hysteresis 전류
  - 내장 boot diode 여부
  - BIAS ≤ VIN 조건
  - VCC 최소 용량(현재 1 µF)
- LT3010: ~SHDN을 VIN(30 V 이상 과도)에 직결해도 되는지

## 이상 없음 (확인함)
- **LM5175 pin 배정**: KiCad 심볼 1~29와 대조했고, EP는 pad 29입니다. CS/CSG, ISNS ± Kelvin, BOOT·HDRV·LDRV·SW 짝이 맞습니다.
- **FET 논리 연결**: Q1(VIN–SW1), Q2(SW1–CS), Q3(SW2–CS), Q4(SW2–VOUT_INT)가 맞습니다.
- **R_Shunt**: 심볼 1·4(force) / 2·3(sense)가 WSK2512 pad 배치와 일치하고, 각 sense pad가 같은 쪽 force 옆에 있습니다.
- **INA240**: REF1 → VS, REF2 → GND, IN+가 상류 쪽입니다.
- **comparator 극성 4개**: 모두 맞습니다(정상일 때 출력이 release됩니다).
- **BIAS 게이팅**: Q6 Vgs −6 V(정격 ±12 V), D2 방향, 기본 off
- **기동 blanking**: 약 30 ms, D3로 빠른 해제, Q8로 V_SET 0, MOD_OK 논리가 R-1을 해결합니다.
- **EN 경합 해소**: R16 + D1 방향(A = EN)
- **기타**: VIN 부품 ≥ 60 V(S-7), polarized cap 극성, LT3010 3.34 V, OVP 30.4 V, OC 6.04 A
