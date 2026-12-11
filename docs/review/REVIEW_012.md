# REVIEW_012 — CIRCUIT_ARCH_v1 검토 (2026-12-11)

## 판정: **Conditional Go** — J-1, J-2를 반영한 뒤 상세 설계 순서(§8-4)대로 진행하십시오

## 지적 사항 (심각도순)

**[높음] J-1. TEC 차단 경로가 하나뿐입니다 (단일 고장에 취약)**
- 문제: 모든 interlock이 이산 logic → LM5176 EN 한 경로로 모입니다. AND gate 출력이 high로 고착되거나 EN 배선이 끊기면 보호 전체가 무력화됩니다.
- 위험: hot-loop가 멈추면 string당 최대 약 125 W가 hot면에 갇혀 수십 초 안에 모듈이 손상되고 연기가 날 수 있습니다.
- 조치:
  - **다양화된 2차 경로**: hot 블록마다 bimetal thermal cutoff(NC, 70~80 °C, KSD301급)를 두고, 이것이 string 출력 직렬 또는 LM5176 입력 FET를 직접 끊게 하십시오. MCU, logic, 전원 어느 것과도 독립된 수동 소자입니다.
  - **fail-safe 극성**: EN은 pull-down 기본값 + active-high로 합니다. NTC가 open·short되면 trip 쪽으로 판정되도록 divider를 구성합니다. 이렇게 하면 배선 단선 = 차단이 됩니다.
  - **interlock 입력 교체**: hot loop의 interlock 입력은 **pump tach가 아니라 유량 pulse**로 하십시오. 공기 유입이나 QD 분리 상태에서도 tach는 정상으로 나옵니다. tach와 유량을 OR로 묶어 써도 됩니다.
  - **OVP**: LM5176 OVP를 약 30 V로 설정해 FB 저항 open에 대비하십시오.
  - **latch 정책**: 전원 투입 시 tripped 상태로 시작하고, MCU self-test 후 해제합니다. 과온 trip은 자동 reset 횟수를 제한(예: 시간당 3회)하십시오.

**[높음] J-2. LM5176 구동 구조**
- **Seebeck pre-bias와 역전류**: 동기식 4-switch를 FPWM으로 운전하면 sink가 가능합니다. 정지 직후나 staging으로 재기동할 때 Seebeck 약 4 V가 걸린 상태에서 설정값을 그보다 낮게 주면 **TEC에 역전류가 흘러 cold면을 가열**하고, 입력 쪽으로 역급전합니다. "단방향" 가정이 성립하지 않습니다.
  - → 저부하에서는 DCM(diode emulation) 모드를 쓰거나, 기동 시 측정한 Seebeck 전압부터 ramp하십시오. INA240 음전류를 감지하면 차단합니다.
- **FB 주입의 fail-safe 방향**: STM32가 reset되어 DAC가 Hi-Z가 되었을 때 출력이 **최소**가 되도록 주입 극성을 정하십시오. divider 기본값이 28 V이고 DAC로 끌어내리는 구조는 반대입니다.
- **2차 LC 필터**: FB를 필터 뒤에서 취하면 voltage loop 안에 이중 pole이 들어가 phase margin이 무너집니다. FB는 1차 출력단에서 취하고, 2차 필터는 damping RC로 Q ≤ 1로 만드십시오.
- **바깥 전류 loop 대역**: 내부 loop crossover의 1/10 이하로 두십시오(1 kHz면 충분).
- **open string 판정**: V 상승 + I 약 0이면 open입니다. 자동으로 해당 밸브를 닫는 시퀀스에 연결하십시오.

**[중간] J-3. 분기 밸브의 종류가 맞지 않습니다**
- 문제: glycol 분기 2개는 **비례 제어**인데, power tree는 on/off(H-bridge, end-switch)로 취급합니다.
- 조치: 0~10 V(또는 2~10 V) modulating actuator와 위치 feedback을 쓰거나, floating(3-point) 제어 + potentiometer feedback을 쓰십시오. modulating형은 유지 전력이 1~3 W이므로 power tree를 수정해야 합니다.

**[중간] J-4. 양액 접지와 누설**
- **heater를 low-side로 스위칭하면** OFF 상태에서도 발열체가 +24 V에 걸립니다. 피복이 열화되면 상시 누설과 전식이 생깁니다.
  - → relay를 high-side에 두거나 양극을 차단하십시오.
- **코일 본딩 전류 감시를 heater interlock으로도 쓰십시오**(예: > 1 mA면 trip). GFCI와 같은 역할을 합니다.
- **TEC 단자(0~28 V) 누설**: 단열 함 안이 결로되면 TEC 단자에서 GND에 본딩된 Cu 블록으로 누설이 생깁니다. 둘레가 밀봉된(sealed) TEC를 쓰고, lead를 실리콘으로 마감하고, 함 기밀과 흡습제를 적용하십시오.
- 절연 domain의 탐침 입력에 ESD TVS를 다십시오(보충할 때 사람이 양액을 만짐).

**[중간] J-5. ESP32 상실 시 동작**
- 문제: STM32가 "마지막 설정값 유지"만 하면, 밤에 외기가 떨어질 때 고정 전류 때문에 과냉됩니다.
- 조치:
  - **제어용 수온 RTD를 STM32에 직결**하고, 단순 PI 백업 loop를 두십시오.
  - 정전 + Wi-Fi 상실 후 광주기를 유지하려면 RTC가 필요합니다. backup은 **supercap**(배터리 아님)으로 하십시오.
  - ESP32 경유 STM32 bootloader(펌웨어 갱신 경로)를 정의하십시오.

**[중간] J-6. AFE 보드 위치와 링크**
- 문제: 절연 I²C를 보드 간 케이블로 보내면 잡음과 용량에 취약합니다. 또 냉수 구역 벽은 결로 환경입니다.
- 조치:
  - AFE는 칸막이의 bay 쪽(건조측)에 두고 탐침은 gland로 관통하십시오.
  - 절연 소자는 AFE 보드 위에 두고, 제어 보드와의 링크는 UART/RS-485로 하십시오.
  - conformal coating을 하십시오.

**[낮음] J-7. 기타**
- ESP32는 3.3 V에서 피크 약 500 mA를 씁니다. 3.3 V 레일 "1 W"는 부족하고, 센서 아날로그 레일과 분리해야 합니다.
- 가지별 fuse/PTC(소선 보호), 입력 CM choke·π filter, LM5176 2개의 SYNC 180° interleave(입력 ripple 감소)
- LED string Vf가 buck headroom(< 약 21 V) 안에 드는지 확인
- 상부 cap LED 과온 derating

## §8 결정 권고
1. **AFE**: Atlas EZO + 절연 carrier(1차) — 동의
2. **보드 구성**: 3장 — 동의
3. **통신**: STM32 ↔ ESP32는 같은 보드 안 UART + CRC로 충분합니다. 보드 간(AFE) 링크는 절연 UART/RS-485로 하십시오.

## 이상 없음
- 입력 hot-swap/breaker
- fallback 점(입력 5.5 A) 기준 소자 설계
- heater 이중 차단 개념
- 화학 센서 영역별 절연
- 탐침 차폐 한 점 접지
- 순차 기동과 밸브 동시 구동 금지
- 보드 방열·커넥터 방향
