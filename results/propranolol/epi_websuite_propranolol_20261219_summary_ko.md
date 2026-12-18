# EPI Suite Propranolol 중성형 예측 결과

## 실행 정보

- 실행 상태: COMPLETED (공식 공개 API HTTP 200)
- 실행 일시: 2026-12-19 00:53:54 +09:00 (Korea Standard Time)
- 서비스: US EPA가 안내하는 EPI Suite Web Suite BETA, EPI Suite BETA v1.0
- 출력 모델: MPBPWIN v1.44, WSKOWWIN v1.43, WATERNT v1.0
- 입력: 중성형 Propranolol, SMILES `CC(C)NCC(O)COc1cccc2ccccc12`
- 증기압 온도: 서버 응답 기본값 25 °C
- 실험값: 응답의 모든 관련 `experimentalValues` 배열이 비어 있음. 아래 값은 전부 예측값.
- 서비스 상태: API 정보는 `degraded` 및 `estimateActive=false`를 보고했으나, 실제 물질 요청은 HTTP 200으로 완전한 모델 출력을 반환함.
- 인증: 이번 공개 웹/API 요청에는 인증이 필요하지 않았음.

## 예측값

| 물성 | 예측값 | 단위 및 조건 | 모델 |
|---|---:|---|---|
| MP (녹는점) | 132.757889 | °C | MPBPWIN v1.44, selected estimate |
| BP (끓는점) | 386.476654 | °C | MPBPWIN v1.44 |
| VP (증기압) | 3.820321985677 × 10⁻⁸ | mmHg, 25 °C | MPBPWIN v1.44, selected (Grain) |
| VP (동일 예측 환산값) | 5.093329677744 × 10⁻⁶ | Pa, 25 °C | MPBPWIN v1.44, selected (Grain) |
| Water Solubility (수용해도) | 1,293.1 | mg/L, 25 °C; log S = −2.302 mol/L | WSKOWWIN v1.43, 선택값 |
| Water Solubility (수용해도) | 1,717.3 | mg/L, 25 °C; log S = −2.1791 mol/L | WATERNT v1.0, 별도 추정값 |

MPBPWIN 응답에는 녹는점의 구성 추정값(Adapted Joback 174.270 °C, Gold/Ogle 112.002 °C, mean 143.136 °C)도 포함됩니다. 표의 선택값 132.758 °C는 이 구성값들과 평균하지 않았습니다. 증기압에는 Antoine, Grain, Mackay 등 별도 추정 결과도 있으므로 원시 응답을 함께 보존했습니다.

## 해석 및 한계

EPA는 EPI Suite를 screening-level 물성 추정 도구로 설명합니다. 위 결과는 지정한 중성형 SMILES에 대한 모델 예측이며 실험 측정값이 아닙니다. 입력은 중성형이며 수용액에서의 protonation 평형을 계산한 결과가 아닙니다. WSKOWWIN과 WATERNT의 수용해도 결과는 서로 다른 모델의 추정치이므로 평균하거나 하나의 실험값처럼 취급하지 않습니다. API 응답에는 실험값이 반환되지 않았습니다.

## 재현 및 원본 파일

- 요청 조건 및 실행 메타데이터: `raw/epi_websuite_propranolol_20261219_run_metadata.json`
- 원시 API 응답: `raw/epi_websuite_propranolol_20261219_response.json`
- EPA 서비스 안내: https://www.epa.gov/tsca-screening-tools/epi-suitetm-estimation-program-interface
- EPI Web Suite: https://episuite.dev/EpiWebSuite/#/
