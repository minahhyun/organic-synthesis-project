# Propranolol 합성 경로 예측 및 계산 결과

프로프라놀롤(Propranolol)의 AI 합성 경로·반응 조건 예측을 문헌 경로와 비교하고, MOPAC 및 EPA EPI Suite를 이용한 추가 계산 결과를 정리한 프로젝트입니다.

## 대상 물질

- 중성형 SMILES: `CC(C)NCC(O)COc1cccc2ccccc12`
- 양성자화형은 MOPAC 전하 계산과 ESP 계산 비교에 사용했습니다.

## 디렉터리

- `report/`: 한국어 보고서와 보고서 그림
- `results/propranolol/`: AI 프로그램 출력, 실행 상태, 표와 물성 예측
- `analysis/`: MOPAC 입력·출력, 원자 전하 자료, ESP 격자와 Discovery Studio 준비 파일
- `skill/`: 보고서 작성 보조 지침 및 스크립트

## 보고서와 주요 분석 자료

- 제출용 최종 보고서: [PDF](report/propranolol_report_ko_mopac_epi_20261219_submission.pdf) · [DOCX](report/propranolol_report_ko_mopac_epi_20261219_submission.docx)
- 이전 공개 보고서: [PDF](report/propranolol_report_ko_mopac_epi_20261219.pdf) · [DOCX](report/propranolol_report_ko_mopac_epi_20261219.docx)
- 보고서에 포함된 그림: [AiZynthFinder 경로 그림](report/figures/fig1_route.png), [조건 후보 그림](report/figures/fig2_conditions.png), [중성형 표면 그림](report/figures/propranolol_neutral.png), [양성자화형 표면 그림](report/figures/propranolol_protonated.png)
- MOPAC PM7 전하 결과: [분자 요약 CSV](results/propranolol/mopac_molecule_summary_PM7_20261219.csv), [원자별 전하 CSV](results/propranolol/mopac_atom_charges_PM7_20261219.csv), `analysis/mopac_charges_20261218/outputs/auxiliary/`
- MOPAC ESP 준비 자료: `analysis/propranolol_esp_dsv2025/ready_for_discovery_studio/`의 SDF·GRD·MOPAC 출력
- EPI Suite 원시 예측: `results/propranolol/raw/epi_websuite_propranolol_20261219_response.json` 및 실행 메타데이터
- AI 프로그램 원시 출력과 상태: `results/propranolol/raw/` 및 `results/propranolol/tables/`
- Discovery Studio 설정 검토 화면: `results/propranolol/dsv_*_not_ESP_20261219.png`

보고서에 들어간 중성형·양성자화형 PNG는 확인된 바탕화면 원본과 SHA-256이 일치합니다. 다만 저장된 Discovery Studio 설정은 `Interpolated Charge`, 비활성 `By grid`, 꺼진 범례를 보여 줍니다. 따라서 표면 그림을 검증된 ESP 매핑으로 해석하지 않고, GUI에서 격자를 적용한 결과는 미확인으로 표시했습니다.

## 실행 환경 및 결과 상태

아래 상태는 저장된 실행 기록 기준입니다. 프로그램을 실행한 사실과 그 출력이 수득률 또는 실험 검증을 의미하는 것은 아닙니다.

| 도구 | 확인된 실행 및 출력 | 주의점 |
|---|---|---|
| AiZynthFinder 4.4.1 | 실행 완료, 경로 36개 검색 기록 | 상위 후보의 재고 표시는 경로의 실험 검증을 뜻하지 않습니다. |
| SynthEx (Upstage Solar Pro 4) | 초기 시도는 종료 코드 2, 재개 실행은 0; 단계 기록 완료 | 경로 검토에서 구조 불일치가 표시됐고 최종 stitched route는 비어 있습니다. |
| ASKCOS Context Recommender | 로컬 FastAPI 서비스의 v2 GRAPH 및 v2 FP 요청이 HTTP 200으로 완료; 기록된 환경은 Python 3.8.20, TensorFlow 2.7.4 | v1 응답은 생성물 반향 오류 때문에 통합 결과에서 제외됐습니다. |
| Parrot | 추론 완료; Windows 호환성 래퍼 사용 기록 | 예측 조건은 모델 출력이며 실험 조건으로 검증된 것은 아닙니다. |
| DRFP | 2048-bit 반응 지문 생성 완료 | 이 프로젝트 실행 기록에는 DRFP 수율 회귀 모델 실행이 없습니다. 지문 자체는 수율 예측값이 아닙니다. |
| RXN Yield | 원시 모델 출력 생성 | 기록상 이 반응에 적용 가능한 수율로 판정되지 않아 수치로 보고하지 않았습니다. |
| Yield-BERT | 유효한 실행·검증 데이터가 확인되지 않음 | 수율 예측을 수행한 것으로 취급하지 않았습니다. |

모델별 버전, 저장된 원시 출력과 실행 상태는 `results/propranolol/raw/` 아래 자료를 확인하세요. 모든 모델을 한 번에 실행하는 통합 명령은 이 프로젝트에 준비되어 있지 않습니다. 모델을 재실행하려면 해당 모델의 공식 저장소, 기록된 버전·체크포인트, 개별 환경과 인증 설정이 필요합니다. API 키와 비밀번호는 저장소에 넣지 마세요.

## MOPAC 및 EPI Suite

- MOPAC v23.2.5 PM7 OPT AUX 계산과 형식전하(CHARGES) 확인은 중성형·양성자화형 모두 실행 완료 기록이 있습니다. Mulliken 부분전하는 PM7 AUX 출력에서 정리했습니다.
- ESP 격자는 별도의 AM1 ESP/POTWRT 계산에서 생성했습니다. Discovery Studio의 기존 화면은 `Interpolated Charge`였고 `By grid` 적용이 확인되지 않아, GUI의 ESP surface mapping 완료로 간주하지 않습니다.
- EPA EPI Suite Web Suite BETA 요청은 중성형에 대해 HTTP 200 응답이 기록돼 있습니다. MP 132.757889 °C, BP 386.476654 °C, VP 3.820321985677 × 10⁻⁸ mmHg (25 °C), 수용해도 예측값은 WSKOWWIN 1,293.1 mg/L 및 WATERNT 1,717.3 mg/L입니다.
- EPI Suite 값은 모델 예측값입니다. 응답에 실험 물성값이 없으며, 서로 다른 수용해도 모델의 추정값은 평균하지 않았습니다.

## 결과 해석 범위

실제 합성 실험은 이 프로젝트에서 수행하지 않았습니다. 따라서 문헌 수득률, 모델이 출력한 원시 숫자, 반응 경로 점수, 물성 예측값을 서로 혼동하지 마세요. AI 경로는 합성 가설이며 실험 성공이나 실제 수득률의 증거가 아닙니다. MOPAC 전하·ESP 및 EPI Suite 물성은 분자 특성의 보조 자료로만 해석합니다.

## 재실행 및 자료 추적

1. 먼저 `results/propranolol/raw/program_run_status.json`, `model_versions.json`과 개별 원시 응답을 읽어 각 도구의 실행 여부와 버전을 확인합니다.
2. MOPAC 입력과 계산 출력은 `analysis/mopac_charges_20261218/` 및 `analysis/propranolol_esp_dsv2025/`의 입력·출력·상태 파일에서 확인합니다.
3. EPI Suite 입력, 원시 응답과 실행 시각은 `results/propranolol/raw/epi_websuite_propranolol_20261219_*` 파일에 기록되어 있습니다.
4. 상용/외부 모델은 각 공식 설치 안내를 따르고, 필요한 키는 로컬 프로세스 환경에만 제공합니다. 이 저장소에 비밀키를 기록하지 않습니다.

재현에 필요한 운영체제 경로와 계정 정보가 포함된 원본 실행 파일은 공개 전에 경로를 제거한 사본으로 교체하거나 공개 대상에서 제외해야 합니다.

## 주요 공식 자료

- [AiZynthFinder](https://github.com/MolecularAI/aizynthfinder)
- [SynthEx](https://github.com/schwallergroup/synthex)
- [ASKCOS Context Recommender](https://gitlab.com/mlpds_mit/askcosv2/context_recommender)
- [Parrot](https://github.com/wangxr0526/Parrot)
- [DRFP](https://github.com/reymond-group/drfp)
- [RXN Yield](https://github.com/rxn4chemistry/rxn_yields)
- [US EPA EPI Suite](https://www.epa.gov/tsca-screening-tools/epi-suitetm-estimation-program-interface)
- [EPI Web Suite](https://episuite.dev/EpiWebSuite/#/)