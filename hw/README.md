# hw/ — 회로도 (KiCad 10)

| 폴더 | 내용 | 상태 |
|---|---|---|
| `tec_module/` | TEC driver 모듈 (LM5175, 2S TEC string 1개) | **rev B** — REVIEW_018 반영, ERC 0, pad 검사 통과. PCB 착수 전 남은 확인: SLOPE, SYNC 감쇠, TDSON↔DQJ 랜드 |

- 회로도는 Python 생성기로 만든다: `python3 build_tec_module.py` → `tec_module/tec_module.kicad_sch`
  - `schgen.py`: 심볼 + 핀 stub + net label 작성기 / `symlib.py`: KiCad 표준 라이브러리에서 심볼 추출
  - 연결은 모두 net label 방식이므로 netlist가 생성기 설명과 정확히 같다. `tec_module/netlist_intent.json`과 KiCad export netlist를 비교해 검증
- KiCad에서 직접 수정한 뒤에는 생성기를 다시 돌리지 말 것(덮어씀). 직접 편집으로 넘어갈 시점은 PCB 착수 때 결정
- 생성기 끝에서 **심볼 pin ↔ footprint pad 자동 검사**(schgen.check_pads) 실행
- 산출물: `tec_module.pdf`(벡터), `tec_module.png`, `tec_module_bom.csv`(Spec 열 포함), `tec_module.net`, `erc.rpt`(0 violations)
- 심볼·footprint는 모두 KiCad 10 표준 라이브러리. Windows KiCad 10에서 `tec_module.kicad_pro`를 열면 된다
