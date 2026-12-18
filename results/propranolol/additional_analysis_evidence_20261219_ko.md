# Propranolol 추가 분석 자료 정리

작성일: 2026-12-19 (KST)
목적: 보고서 작성 전 실제 실행 자료와 검증 범위를 기록. 이 파일은 최종 보고서가 아니다.

## 1. Discovery Studio Visualizer 및 ESP 자료

### 파일과 실제 계산

| 구조 | SDF | GRD | 형태 및 총전하 | 상태 |
|---|---|---|---|---|
| 중성형 | `analysis/propranolol_esp_dsv2025/ready_for_discovery_studio/neutral/propranolol_neutral_ESP.sdf` | `analysis/propranolol_esp_dsv2025/ready_for_discovery_studio/neutral/propranolol_neutral_AM1_ESP.grd` | C16H21NO2, 40 원자, 전하 0, R형 | MOPAC v23.2.5 AM1 OPT ESP POTWRT AUX 완료 |
| 양성자화형 | `analysis/propranolol_esp_dsv2025/ready_for_discovery_studio/protonated/propranolol_protonated_ESP.sdf` | `analysis/propranolol_esp_dsv2025/ready_for_discovery_studio/protonated/propranolol_protonated_AM1_ESP.grd` | C16H22NO2+, 41 원자, 전하 +1, R형 | MOPAC v23.2.5 AM1 OPT ESP POTWRT AUX 완료 |

GRD는 MOPAC ESP 표면점 출력(`.esp`)을 바탕으로 만든 Insight II 형식의 3차원 격자다. 임의로 색칠한 값이나 CHARGES/Mulliken 원자전하가 아니다. 두 격자는 각각 3,997,022 및 3,997,025 bytes이고 텍스트 헤더에 potential in a.u.로 표시되어 있다. 두 격자의 차원은 68 × 68 × 68, 셀 길이는 각 축 23.8 Å, 표본 간격은 0.35 Å이며 좌표 범위와 좌표계는 공통 설정이다. 원시 MOPAC 표면점 전위(atomic units, Hartree/e)를 8개 최근접 점 역거리제곱 가중법으로 보간했다. 공통 권장 색 범위는 −0.20~+0.20 a.u., 0 중심이다.

계산 기록 `analysis/propranolol_esp_dsv2025/esp_point_map_status.json`은 중성형과 양성자화형을 모두 exit code 0, COMPLETED로 표시한다. 계산 입력·출력 및 원 표면점은 각 구조의 같은 `ready_for_discovery_studio` 폴더에 있는 `_MOPAC.mop`, `_MOPAC.out`, `_MOPAC.arc`, `_MOPAC.esp`, `_ESP_points.csv`에 보존되어 있다. 시각화 설정과 파일 연결 정보는 `analysis/propranolol_esp_dsv2025/ready_for_discovery_studio/visualization_settings.json` 및 `README_Discovery_Studio_ko.md`에 기록되어 있다. 두 구조는 동일한 R 입체형과 공통 격자 조건으로 맞춰져 있다.

### Discovery Studio GUI 검증 결과

바탕화면의 `[external local path omitted] 및 `[external local path omitted] 존재한다. 저장된 설정 화면에서 둘 다 `Soft` surface, `Interpolated Charge`, 비활성화된 `By grid`, 꺼진 `Legend`를 확인했다. 색상 설정은 Red–White–Blue, 99 bands, −0.1000~+0.1000이었다. 그러므로 해당 `.dsv` 문서의 표면은 MOPAC ESP가 아닌 Discovery Studio의 부분전하 보간 표시이며, 그 화면을 ESP 결과로 사용할 수 없다.

GUI 설정의 증거 이미지는 다음과 같으며 파일명에 표시했듯 ESP 결과 이미지가 아니다.

- `results/propranolol/dsv_neutral_surface_settings_not_ESP_20261219.png`
- `results/propranolol/dsv_neutral_charge_scale_not_ESP_20261219.png`
- `results/propranolol/dsv_protonated_surface_settings_not_ESP_20261219.png`
- `results/propranolol/dsv_protonated_charge_scale_not_ESP_20261219.png`

Discovery Studio Visualizer 2025는 설치되어 실행 중인 것을 확인했다. 그러나 준비된 SDF/GRD를 GUI에서 열어 `By grid`를 적용하고 표면 및 범례가 실제 렌더되는지 확인하는 단계는 완료되지 않았다. 따라서 ESP PNG, GUI에서 격자를 성공적으로 적용했다는 주장, 최종 비교 화면은 현재 자료에 없다. 원본 `.esp`와 격자 계산 자체가 완료된 사실과 GUI 매핑 완료 여부를 구분한다.

## 2. EPI Suite Web Suite 예측

2026-12-19 00:53:54 KST에 EPA EPI Suite Web Suite BETA 공개 API 요청을 실행했다. 인증 없이 HTTP 200으로 결과를 받았다. 입력은 중성형 SMILES `CC(C)NCC(O)COc1cccc2ccccc12`였다. 예측 모델은 MPBPWIN v1.44, WSKOWWIN v1.43 및 WATERNT v1.0이다.

| 물성 | 프로그램 예측값 | 조건/단위 | 모델 |
|---|---:|---|---|
| MP (녹는점) | 132.757889 | °C | MPBPWIN v1.44 selected estimate |
| BP (끓는점) | 386.476654 | °C | MPBPWIN v1.44 |
| VP (증기압) | 3.820321985677 × 10⁻⁸ mmHg = 5.093329677744 × 10⁻⁶ Pa | 25 °C | MPBPWIN v1.44 selected (Grain) |
| Water solubility (수용해도) | 1,293.1 mg/L; log S = −2.302 mol/L | 25 °C | WSKOWWIN v1.43 selected |
| Water solubility (별도 추정) | 1,717.3 mg/L; log S = −2.1791 mol/L | 25 °C | WATERNT v1.0 |

응답의 각 물성 experimentalValues는 비어 있다. 따라서 위 수치는 모두 프로그램 예측값이며 실험 측정값이 아니다. API 상태 정보가 degraded였지만 개별 요청은 완전한 모델 출력을 반환했다. 양성자화형은 EPI Suite 예측에 입력하지 않았다. 원본과 실행 조건은 `results/propranolol/raw/epi_websuite_propranolol_20261219_response.json`, `results/propranolol/raw/epi_websuite_propranolol_20261219_run_metadata.json`, 요약은 `results/propranolol/epi_websuite_propranolol_20261219_summary_ko.md`에 있다.

## 3. MOPAC 구조·전하 계산

### 구조 확인

| 구조 | 분자식 | 총 원자 수 | 수소 수 | 총 형식전하 |
|---|---|---:|---:|---:|
| 중성형 | C16H21NO2 | 40 | 21 | 0 |
| 양성자화형 | C16H22NO2+ | 41 | 22 | +1 |

양성자화형은 아민 N에 수소 1개를 추가한 구조다. 무거운 원자 19개의 연결은 같고 N은 원자 번호 4다.

### 계산 및 출력값

- MOPAC v23.2.5의 `PM7 OPT CHARGES` 보정 입력은 형식전하 목록만 확인하고 SCF 전에 종료했다. 중성형은 전하 원자 없음, 총전하 0; 양성자화형은 N에 형식전하 +1, 총전하 +1로 확인했다. 이는 형식전하 점검이지 전자밀도 기반 원자 부분전하 계산이 아니다.
- 별도 `PM7 OPT AUX` 실행은 두 구조 모두 정상 종료했고, `.aux`의 Mulliken 부분전하를 추출했다.

| 값 | 중성형 | 양성자화형 | 구분 |
|---|---:|---:|---|
| N 형식전하 | 0 | +1 | CHARGES formal listing |
| N Mulliken 부분전하 (e) | −0.57002 | −0.21544 | PM7 OPT AUX |
| 하이드록실 O (원자 7), 부분전하 (e) | −0.55850 | −0.52112 | PM7 OPT AUX |
| 에터 O (원자 9), 부분전하 (e) | −0.37133 | −0.48156 | PM7 OPT AUX |
| 모든 원자의 Mulliken 부분전하 합 (e) | 0.00000 | +1.00001 | PM7 OPT AUX; 반올림 오차 포함 |
| MOPAC 출력 DIPOLE HYBRID TOTAL | 0.845 | 0.753 | 출력 전기쌍극자 값; 단위/해석은 원본 출력과 MOPAC 표기 확인 필요 |

양성자화형 N의 형식전하가 +1인 사실과 Mulliken 부분전하가 −0.21544인 값은 서로 모순되지 않는다. 형식전하는 원자에 부여된 정수 전하이고, Mulliken 값은 분자 전체 전자밀도를 원자별로 분배한 부분전하다. 출력 표기 `HYBRID TOTAL`의 수치만 기록했으며, 해당 수치로 반응속도나 반응성을 단정하지 않는다.

최초 시도는 MOPAC 제목 다음 주석 행 누락으로 좌표 처리 오류가 발생해 무효 처리했다. 입력 구조 자체는 바꾸지 않고 설명 행을 넣은 별도 입력으로 재실행했다. `.out`이 정상 종료한 두 PM7 OPT AUX 출력에서 부분전하를 추출했다. 실행 상태, 입력·출력 및 상세 기록은 `analysis/mopac_charges_20261218/`에 있다. 결과 CSV는 `results/propranolol/mopac_atom_charges_PM7_20261219.csv`, `results/propranolol/mopac_molecule_summary_PM7_20261219.csv`이다. 검증 실행물은 `results/propranolol/raw/mopac_verified_20261219/`에 있다.

ESP는 별도 AM1 계산(`AM1 OPT ESP POTWRT AUX`)에서 생성했다. 이 AM1 ESP 계산과 PM7 CHARGES/Mulliken 계산은 서로 다른 목적·방법의 결과이므로 합쳐 해석하면 안 된다.

## 4. AI 합성 경로 결과와 연계 가능한 해석

- MOPAC 형식전하·부분전하는 분자 안의 전하 분포와 극성 중심을 설명하는 보조 자료다. 특정 결합이 실제 합성 단계에서 더 빠르게 반응한다거나 수득률이 높다는 직접 증거가 되지 않는다.
- EPI Suite의 예측 MP/BP/VP/수용해도는 중성 분자의 물성 스크리닝 자료다. 반응 수득률이나 합성 조건의 성공을 예측한 값은 아니다. 두 수용해도 결과는 서로 다른 모델의 추정치라 합산·평균하지 않는다.
- 3차원 SDF로 구조와 기능기 위치를 시각적으로 보여줄 수 있지만, 현재 실제 ESP 렌더 또는 입체 접근성 계산 결과는 없다. 반응 접근성·입체 장애는 시각적 정성 검토를 넘어서 결론 내릴 자료가 확인되지 않았다.
- 이 자료는 AI 경로가 제안한 반응 중심의 전자적·물리적·구조적 맥락을 설명할 수 있지만, AI 경로의 실험적 검증이나 수득률 대체값으로 쓸 수 없다.

## 5. 보고서 작성 전에 사용자 측에서 필요한 단계

1. Discovery Studio에서 각 SDF와 짝이 맞는 GRD를 별도 문서로 연다.
2. 같은 조건으로 solvent surface, probe 1.4 Å, `By grid`, 해당 구조의 GRD를 선택한다.
3. 양쪽에 동일한 −0.20~+0.20 a.u. 범위 및 0 중심 색상 범위를 지정하고 범례를 켠다.
4. 분자 방향, 크기, 배경 및 표면 조건을 맞춘 후 각각 PNG로 저장하고, 실제로 범례와 전위 범위가 표시되는지 확인한다.
5. 양성자화 구조는 고립 양이온 모델임을 보고서에 명시한다. 실제 시료의 염 형태, 용액 pH와 protonation 평형은 별도 확인이 필요하다.

## 참고 공식 자료

- US EPA, EPI Suite™ Estimation Program Interface: https://www.epa.gov/tsca-screening-tools/epi-suitetm-estimation-program-interface
- EPI Web Suite: https://episuite.dev/EpiWebSuite/#/
- MOPAC open-source release citation shown in output: J. E. Moussa and J. J. P. Stewart, “MOPAC: An open-source semiempirical molecular orbital program,” *Journal of Open Source Software* 11(119), 8025 (2026), https://doi.org/10.21105/joss.08025
