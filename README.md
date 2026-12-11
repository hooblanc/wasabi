# wasabi — 고추냉이 1포기 소형 스마트팜

외형 40 × 60 × 75 cm, TEC(Peltier) 냉각, 수경 재배. 회로·기구 설계 저장소.

## 구조
| 경로 | 내용 |
|---|---|
| `docs/DESIGN_BASELINE.md` | 설계 기준 문서 (단일 기준, 결정 로그 D1~) |
| `docs/CIRCUIT_ARCH_v3.md` | 회로 아키텍처 (보드 구성, power tree, 보호 체계, 센서·접지) |
| `docs/CIRCUIT_DETAIL_0x_*.md` | 회로 상세 (01 입력 보호·interlock, 02 TEC driver 모듈, 03 센서 AFE·접지) |
| `docs/TEST_PLAN_v2.md` | 시제품 측정 계획 |
| `docs/PARTS_SELECTION_v4.md` | 부품 선정 |
| `docs/review/` | 독립 검토 보고서 REVIEW_001~ |
| `docs/rfq/` | 견적 요청 사양서 |
| `hw/main_board/`, `hw/tec_module/` | KiCad 10 프로젝트 |
| `hw/lib/` | 자체 심볼·풋프린트 + 핀 대조표 |
| `tools/` | 열·회로 계산 스크립트, 블록 다이어그램 생성기 (`python3 -I tools/<script>.py`) |
| `drawings/` | 블록 다이어그램 (`wasabi_block_diagram_v6.pdf` 5장), 기구 배치도 |

## 작업 규칙
- KiCad 10 (공식 라이브러리 기본 구성)
- 회로 변경 시 블록 다이어그램을 함께 갱신
- 설계 변경은 독립 검토(REVIEW_xxx) 후 기준 문서에 반영
