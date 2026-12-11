# REVIEW_017 — 회로도 착수 전 전체 재검토 (2026-12-11, 기준 커밋 8755cc4)

- 대상: BASELINE v2.0, ARCH v3.6, DETAIL_01 v1.4 / 02 v1.1 / 03 v1.1, PARTS_v4, TEST_PLAN_v2, tools/calc_*.py
- 표기:
  - **[필수]** 착수 전 반드시 반영
  - **[권장]** 반영 권장
  - **[참고]** 참고
  - **◆회로도 반영 필수** TEC 모듈 회로도(핀 배정·정격·부품)에 직접 영향

## 판정: TEC 모듈 회로도 착수 **Conditional Go**
- R-1, R-2, R-3, S-5를 회로도에 반영하는 조건입니다.
- 나머지는 문서를 정리하는 수준입니다.

## A. 설계자 자체 지적 (S-1~S-7) 판정

| # | 판정 | 의견·수정안 |
|---|---|---|
| S-1 [필수] | **동의 + 추가** | 지적한 항목에 더해 아래도 남아 있습니다. ① ARCH 커넥터 표의 "TCO 루프 → load switch gate 구동선 직렬" ② ARCH §3-4의 "LM5175 DCM 지원 여부 확인 필요"(이미 확인됨) ③ ARCH §3-6 "150~200 kHz"(DETAIL_02는 200 kHz 고정) ④ ARCH §5 "코일 → glycol loop → Cu 블록"(REVIEW_016 이후 절연 이음) ⑤ DETAIL_01 §0-1 "0.8~28 V 출력"과 §4-1 "최소 on-time(24 → 0.8 V)" → 2.0 V ⑥ BASELINE line 116·122·123·137의 LM5176, PARTS_v4 §2, TEST_PLAN T8 제목. 결정 로그(D48 등)는 이력이므로 그대로 두고, 본문만 고치십시오. |
| S-2 [필수] | 동의 | 코드블록의 15 A를 S-3 결론값으로 통일하십시오. |
| S-3 [필수] | **동의** | 퓨즈 연속 정격은 통상 정격의 약 75%이고, 50 °C derating(약 0.85~0.9)까지 곱하면 10 A T 퓨즈는 약 6.5 A가 한계입니다. 7.1 A를 장기간 흘리면 피로로 열립니다. **15 A T(32 V DC 정격) + 잠금형 입력 커넥터 ≥ 15 A**로 하고, I²t가 LM5069 FET SOA보다 위에 있는지 확인하십시오. 18 V 9.4 A 상황은 bus < 21 V 상한 정책(140 W → 7.8 A)으로 이미 막혀 있습니다. |
| S-4 [필수] ◆ | 동의 | 핀 정격을 **연속 8.2 A, 단시간 12.3 A(I_LIM max × timer)**로 정하십시오. GND도 같은 핀 수로 맞추고, 55 °C에서의 contact derating을 반영하십시오. |
| S-5 [필수] ◆ | **동의, 원인 보강** | 핵심 원인은 sink 항($I_{sink}R_t$)이 **soft-start로 비례 축소되지 않는다**는 점입니다. V_SS가 약 0.5 V를 넘는 순간 출력 목표가 거의 계단처럼 $V_{SS}(1+R_t/R_b) + I_{sink}R_t$로 뜁니다. 출력 cap 충전 전류 약 2 A에 더해 **TEC 전류도 26 V/4 Ω ≈ 6.5 A까지 오르므로 OC comparator(6.0 A)가 trip**합니다. 제안한 base 저항(약 1 kΩ)과 펌웨어 규칙에 더해, **PGOOD가 high가 되기 전에는 sink 경로를 HW로 0으로 묶기**를 권장합니다. 10:1 분압 노드에 소신호 NMOS를 두고 PGOOD로 제어하면 됩니다. NMOS로 바꾸면 B-C 주입은 사라지지만 계단 문제는 그대로 남습니다. |
| S-6 [참고] | 동의 | bus가 약 21 V 미만이면 LED 전류가 headroom 부족으로 떨어집니다. 저입력 정책(감광)과 같은 방향이므로 문서에 명시만 하면 됩니다. |
| S-7 [필수] | 동의 | **"24 V bus 직결 소자 입력 정격 ≥ 60 V" 규칙**을 ARCH §2에 추가하십시오. 대상은 12 V·5 V buck, LED buck, pump·밸브 driver FET, 카메라 현지 buck(긴 24 V 케이블), 모듈 LDO, interlock LDO입니다. LM5175는 VIN 동작 42 V / abs 60 V이므로 clamp 53 V 과도는 abs 이내입니다. |

## B. 추가 지적

**R-1 [필수] ◆ MOD_OK·load switch PGD 때문에 기동이 불가능합니다 (deadlock)**
- 문제: MOD_OK = PGOOD ∧ … ∧ LS PGD이고, MOD_OK는 FAULT_A(latch CLR)에 들어갑니다.
  - EN_A가 low이면 load switch가 꺼지고 LM5175도 정지하므로 PGOOD와 PGD가 모두 low입니다.
  - 그러면 **MOD_OK = fault 상태가 상시 유지**되고, "fault가 있는 동안 reset 무시" 규칙 때문에 **EN을 영원히 올릴 수 없습니다**.
  - staging으로 꺼둔 string도 다시 켤 수 없습니다. soft-start 중(PGOOD low, 약 11 ms)에도 trip이 납니다.
- 수정안: 모듈 안에서 **PGOOD와 PGD 판정을 "EN high 이후 blanking(≥ 20 ms, SS + LS 기동)"으로 자격화**하십시오.
  - MOD_OK = ¬(EN_dly ∧ ¬PGOOD) ∧ ¬OVP ∧ ¬OC ∧ ¬음전류 ∧ NTC 정상
  - EN_dly는 EN의 RC 지연 + Schmitt
  - 단, 모듈 무전원일 때 MOD_OK가 low로 읽히는 것은 커넥터 빠짐 검출과 충돌합니다. **PRESENT를 별도 fault로** 쓰고, MOD_OK의 "무전원 = fault" 의미는 EN_dly 조건 안에서만 적용하십시오.

**R-2 [필수] ◆ EN 노드 경합**
- 문제: 메인 보드 interlock의 74LVC1G08(push-pull) 출력이 모듈 EN 노드에 직결되는데, 모듈의 OVP·OC·음전류 comparator open-drain도 같은 노드를 끌어내립니다. **출력끼리 경합**합니다.
- 수정안: 모듈 입구에 **직렬 저항(약 10 kΩ)**을 두어 local open-drain이 우선하게 하십시오. 모듈 쪽 100 kΩ pull-down은 유지합니다.

**R-3 [필수] ◆ AGND sense 핀이 대전류 귀환 경로가 됩니다**
- 문제: 모듈 AGND와 PGND는 모듈 안에서 연결되고, 메인에서도 AGND sense가 AGND 면에 묶이면 GND 핀과 **병렬 귀환 경로**가 생깁니다. 접촉저항 비(예: 3핀 1.7 mΩ 대 1핀 20 mΩ)로 계산하면 **약 0.4 A가 sense 핀으로** 흐릅니다.
- 수정안: 메인 쪽에서 AGND sense는 **ADC 차동 입력(또는 차동 증폭기)의 기준으로만** 쓰고 메인 GND에 묶지 마십시오. V_SET 분압 하단은 모듈 AGND에 둡니다.

**R-4 [필수] ◆ BIAS 12 V의 전원 순서와 핫플러그**
- 문제: 정비 모드에서 load switch가 24 V를 끊어도 BIAS 12 V는 살아 있습니다. 그러면 VIN 없이 BIAS만 인가된 상태가 되고(LM5175 datasheet의 BIAS/VIN 관계와 역급전 경로 확인 필요), 12 V가 핫플러그됩니다.
- 수정안: BIAS 공급을 **모듈 load switch PGD로 켜는 소형 스위치 + 직렬 diode**로 하십시오. 또는 정비 모드에서 12 V도 함께 차단하십시오.

**R-5 [권장] TCO 루프의 잡음과 nuisance latch-off**
- 문제: 30~50 cm 배선이 고임피던스 UVLO 분압(약 95 k / 15 k)에 직렬로 들어갑니다. 잡음 하나로 -1(latch) load switch가 꺼질 수 있습니다.
- 수정안: UVLO 핀에 약 100 nF를 달고, twisted pair로 배선하십시오. module LS의 R_PWR, C_TIMER, UVLO 저항값, OVLO 처리가 아직 미정이므로 메인 보드 회로도 때 확정하십시오.

**R-6 [권장] ◆ 커넥터 신호 정의 불일치**
- 문제: ARCH 표는 PGOOD와 OVP를 개별 핀으로 두고, DETAIL_01·02는 MOD_OK 하나로 집계합니다.
- 수정안: **MOD_OK(집계, latch 입력) + 진단용 FAULT_CODE(또는 OVP/OC 개별 open-drain)**로 정하고 핀 수를 확정하십시오. 대략 24 V×3, GND×3, AGND_S, EN, V_SET, I_SNS, V_OUT_MON, SYNC, 12 V, MOD_OK, NTC, PRESENT, TCO×2, 진단 1~2로 ≥ 20핀입니다.
- V_OUT_MON은 **수동 분압(÷10, clamp)**으로 하여 모듈 무전원 상태에서도 Seebeck을 읽을 수 있게 하십시오.

**R-7 [권장] ◆ LM5175 EN과 load switch 기동 순서**
- 문제: EN_A 하나가 load switch UVLO 해제와 LM5175 EN을 동시에 올립니다. LM5175가 VIN 상승 중에 기동을 시도할 수 있습니다.
- 수정안: R-1의 EN_dly와 묶어 **LM5175 EN = EN_A ∧ LS PGD**로 하십시오. LM5175 자체 UVLO에만 의존하지 마십시오.

**R-8 [참고] 계산 스크립트**
- calc_tec_module.py의 buck 도통 손실에서 **항상 켜져 있는 Q4(Rds)가 빠졌고**, R_CS 손실(boost 18 V에서 약 0.24 W)도 누락되었습니다. 합계 영향은 약 +0.1~0.3 W로 작아 결론은 유지됩니다.
- 운전점 표, 보상값(zero 879 Hz), ripple, INA240 임계, UVLO·OVLO 저항은 재현했습니다.

**R-9 [참고] datasheet 확인 목록 추가**
- LM5175 SYNC 입력 임계(3.3 V 논리 호환)와 RT 대비 허용 SYNC 범위
- BIAS > VIN 허용 여부
- PGOOD 판정 창·지연
- ISNS 공통모드 30 V

## C. 이상 없음 (재확인)
- V_SET 식·fail-safe 방향, DCM과 역급전 차단, OVP 독립 경로, TCO 75 °C / 전기 trip 70 °C 순서
- 모듈 입력 전류 대비 LS 5 mΩ, 보상 fc 4 kHz / RHP 24.6 kHz
- 인덕터 I_sat ≥ 18 A, 출력 polymer 50 V
