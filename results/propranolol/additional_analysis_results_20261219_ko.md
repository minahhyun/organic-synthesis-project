# 프로프라놀롤 추가 분석 결과 및 검증 자료

검토일: 2026-12-19 (KST). 이 자료는 결과 검토용이며 최종 보고서가 아닙니다. 기존 원본 파일은 변경하거나 삭제하지 않았습니다.

## 1. Discovery Studio 자료 검증

### 바탕화면의 DSV 문서

Discovery Studio Visualizer 2025에서 두 문서를 열어 Surface 설정을 확인했습니다.

- 중성형: `[external local path omitted] (1,205,261 bytes; 수정 시각 2026-12-19 00:45:13)
- 양성자화형: `[external local path omitted] (664,851 bytes; 수정 시각 2026-12-19 00:44:55)

두 파일은 Discovery Studio 문서이고 정적 PNG/JPEG 그림은 아닙니다. 문서에는 분자 표면 장면이 있습니다. GUI에서 확인한 두 문서의 설정은 다음과 같습니다.

| 설정 | 중성형 DSV | 양성자화형 DSV | 검증 결과 |
|---|---|---|---|
| Surface display | Soft | Soft | 동일 |
| Color by | Interpolated Charge | Interpolated Charge | 부분전하 보간 방식 |
| By grid | 비활성화 | 비활성화 | 격자 연결을 확인할 수 없음 |
| Legend | 꺼짐 | 꺼짐 | 표면 범례 없음 |
| Spectrum | Red-White-Blue | Red-White-Blue | 동일 |
| Bands | 99 | 99 | 동일 |
| Min / Max | −0.1000 / +0.1000 | −0.1000 / +0.1000 | 동일한 charge scale |
| Clip outside range | 꺼짐 | 꺼짐 | 동일 |

분자 속성에는 CHARMm force field와 Momany–Rone partial charge method가 기록돼 있습니다. 핵심적으로 GUI의 `Color by`가 `Interpolated Charge`이고 `By grid`는 비활성 상태입니다. 따라서 이들 표면을 MOPAC ESP 결과로 사용할 수 없습니다. 색이 빨강·흰색·파랑으로 보인다는 사실만으로 ESP라고 판정하지 않았습니다.

프로젝트에서 기존 PNG/JPEG ESP 이미지는 발견하지 못했습니다. 이번에 저장한 아래 네 그림은 현재 DSV 설정을 보여 주는 화면 캡처입니다. MOPAC ESP 결과 그림이 아닙니다.

- `dsv_neutral_surface_settings_not_ESP_20261219.png`
- `dsv_protonated_surface_settings_not_ESP_20261219.png`
- `dsv_neutral_charge_scale_not_ESP_20261219.png`
- `dsv_protonated_charge_scale_not_ESP_20261219.png`

### MOPAC ESP 원자료 및 준비된 SDF/GRD

중성형·양성자화형의 MOPAC 계산은 `AM1 OPT ESP POTWRT AUX`로 완료됐습니다. GRD는 MOPAC POTWRT가 계산한 실제 ESP 표면점을 정규 격자에 보간해 만든 Discovery Studio 호환 파일입니다. MOPAC 원시 cube는 아닙니다.

| 형태 | ESP용 SDF의 정확한 경로 | GRD의 정확한 경로 | MOPAC 원시 ESP 경로 |
|---|---|---|---|
| 중성형 | `analysis\propranolol_esp_dsv2025\ready_for_discovery_studio\neutral\propranolol_neutral_ESP.sdf` | `analysis\propranolol_esp_dsv2025\ready_for_discovery_studio\neutral\propranolol_neutral_AM1_ESP.grd` | `analysis\propranolol_esp_dsv2025\ready_for_discovery_studio\neutral\propranolol_neutral_MOPAC.esp` |
| 양성자화형 | `analysis\propranolol_esp_dsv2025\ready_for_discovery_studio\protonated\propranolol_protonated_ESP.sdf` | `analysis\propranolol_esp_dsv2025\ready_for_discovery_studio\protonated\propranolol_protonated_AM1_ESP.grd` | `analysis\propranolol_esp_dsv2025\ready_for_discovery_studio\protonated\propranolol_protonated_MOPAC.esp` |

각 GRD에는 68 intervals/축, 69×69×69 nodes(328,509개 값), 23.8 Å 범위, 0.35 Å 간격이 있습니다. 전위 단위는 MOPAC atomic units (Hartree/e)입니다. 중성형 격자 전위 범위는 −0.050299~+0.018707 a.u.이고 원시 ESP 표면점 범위는 −0.05228281~+0.02072663 a.u.입니다. 양성자화형은 각각 +0.026918~+0.187159 a.u. 및 +0.02429456~+0.19223710 a.u.입니다. 계산 완료 상태는 `analysis/propranolol_esp_dsv2025/esp_point_map_status.json`에서 확인했습니다.

**연결 여부:** 위 ESP용 SDF와 GRD 파일은 존재하지만, 바탕화면의 DSV 문서가 이 파일들을 사용했다는 기록은 확인되지 않았습니다. GUI에서 `By grid`가 비활성 상태이므로 두 DSV 문서에는 ESP 격자가 적용되지 않았습니다. DSV 문서에서 원래 사용한 외부 SDF 경로는 문서 안에서 확인할 수 없었습니다.

[visualization_settings.json](<analysis/propranolol_esp_dsv2025/ready_for_discovery_studio/visualization_settings.json>)의 ±0.20 a.u., 0 중심, Solvent surface/probe 1.4 Å는 공정한 ESP 비교를 위한 권장 조건입니다. 데스크톱 DSV에 적용된 실제 조건은 Soft surface와 charge scale ±0.1입니다. 이 권장 설정과 기존 DSV 설정을 혼동하면 안 됩니다.

## 2. EPI Suite 실제 물성 예측 (중성형)

EPI Suite 데스크톱 프로그램은 현재 PC에서 확인되지 않았습니다. EPA 공식 안내가 다운로드판 대신 EPI Web Suite beta를 안내해 공개 웹/API에 중성형 SMILES를 제출한 실제 실행 결과를 사용했습니다. 실행 시각은 2026-12-19 00:53:54 +09:00, HTTP 상태는 200입니다. API 정보에는 degraded 및 estimateActive=false가 표시됐지만, 물질 요청은 결과를 정상 반환했습니다. 인증은 필요하지 않았습니다.

- EPI Web Suite beta: v1.0 (EPA 안내 기준)
- API 정보 버전: 1.1.0
- 예측 모듈: MPBPWIN v1.44, WSKOWWIN v1.43, WATERNT v1.0
- 입력: 중성형 SMILES `CC(C)NCC(O)COc1cccc2ccccc12`
- 모든 반환값은 `ESTIMATED`; 응답의 실험값 배열 `experimentalValues`는 비어 있음

| 항목 | 예측값 | 모델 및 조건 |
|---|---:|---|
| MP (녹는점) | 132.757889 °C | MPBPWIN v1.44 |
| BP (끓는점) | 386.476654 °C | MPBPWIN v1.44 |
| VP (증기압) | 3.820321985677×10⁻⁸ mmHg = 5.093329677744×10⁻⁶ Pa | 25 °C; MPBPWIN v1.44, Grain selected |
| Water Solubility (수용해도) | 1,293.1 mg/L | 25 °C; WSKOWWIN v1.43 선택값 |
| Water Solubility (별도 예측) | 1,717.3 mg/L | 25 °C; WATERNT v1.0 |

두 수용해도 결과는 서로 다른 모델 출력으로 평균하지 않았습니다. 이는 실험값이 아닙니다. 원시 응답은 `raw/epi_websuite_propranolol_20261219_response.json`, 실행 메타데이터는 `raw/epi_websuite_propranolol_20261219_run_metadata.json`, 기존 실행 요약은 `epi_websuite_propranolol_20261219_summary_ko.md`입니다.

**양성자화형 EPI:** 실행하지 않았습니다. 공식 자료에서 counterion 없는 단독 양이온에 대한 MP/BP/VP·수용해도 모델 적용성을 확인하지 못했습니다. 염의 물성은 반대이온과 조건에 따라 달라질 수 있으므로 중성형 값을 양성자화형에 적용하거나 임의 예측하지 않았습니다.

## 3. MOPAC 결과 및 CHARGES 검증

### 형식전하 확인

MOPAC v23.2.5의 보정된 CHARGES 입력·출력에서 전체 전하를 확인했습니다. CHARGES는 형식전하 원자 확인용이며 SCF, 기하 최적화 또는 전자밀도 기반 부분전하 계산은 하지 않습니다.

| 구조 | 분자식 | 원자 수 | 입력 전하 | CHARGES 실제 출력 |
|---|---|---:|---:|---|
| 중성형 | C16H21NO2 | 40 | 0 | `NO CHARGES FOUND`; 계산 전체 전하 0, 입력과 일치 |
| 양성자화형 | C16H22NO2+ | 41 | +1 | atom 4 질소에 형식전하 +1; 계산 전체 전하 +1, 입력과 일치 |

### PM7 OPT AUX의 전자 특성 및 Mulliken 부분전하

별도 `PM7 OPT AUX CHARGE=0/1` 계산은 두 구조 모두 SCF/최적화와 `MOPAC DONE`까지 완료했습니다. 아래 원자별 부분전하는 AUX 파일의 Mulliken 값입니다.

| 항목 | 중성형 | 양성자화형 |
|---|---:|---:|
| 질소 형식전하 (CHARGES) | 0 | +1 |
| 질소 Mulliken 부분전하 (e) | −0.57002 | −0.21544 |
| 하이드록실 O (atom 7) 부분전하 (e) | −0.55850 | −0.52112 |
| 에터 O (atom 9) 부분전하 (e) | −0.37133 | −0.48156 |
| 전체 Mulliken 부분전하 합 (e) | 0.00000 | +1.00001 |
| 쌍극자 SUM X/Y/Z (Debye) | 2.910 / 1.923 / 1.962 | −8.812 / −2.625 / 0.370 |
| 쌍극자 크기 (Debye) | 4.002 | 9.202 |
| HOMO / LUMO (eV) | −8.634 / −0.402 | −11.438 / −3.350 |
| 열형성 (kcal/mol) | −58.44456 | +75.56489 |

열형성은 조성과 전하가 다른 두 종 사이에서 양성자화 안정도 비교에 직접 쓰지 않습니다. Mulliken 전하와 쌍극자는 계산방법 및 단일 최적화 conformer에 의존하는 예측값이며 실험 측정값이 아닙니다. 용매, pH, counterion 효과는 포함되지 않았습니다. PM7/AUX 전하 결과와 ESP용 AM1/POTWRT 계산은 서로 다른 계산이므로 혼동하지 않습니다.

## 4. AI 경로 결과를 보완할 수 있는 범위

- MOPAC 부분전하·쌍극자는 AI가 제안한 반응중심의 친핵성/친전자성 논의에 전자적 맥락을 더할 수 있습니다. 생성물 두 형태 계산만으로 반응경로, 속도, 수율 또는 전이상태를 검증할 수 없습니다.
- EPI Suite 물성은 중성형에 대한 screening-level 예측으로 물리적 상태·휘발성 논의를 보완합니다. 합성조건이나 수율의 증거는 아닙니다.
- 현재 Desktop DSV는 부분전하 보간 표면입니다. 입체 형상은 볼 수 있지만 MOPAC ESP나 반응물 접근성 검토 결과로 해석할 수 없습니다. 접근성 검토에는 AI 반응물과 반응중심을 포함한 구조가 별도로 필요합니다.

## 5. 원본 및 별도 저장 결과

- 바탕화면 원본 DSV: 위에 적은 두 파일. 원본 파일은 변경하지 않았습니다.
- 준비된 ESP SDF/GRD와 MOPAC 원시 출력: `analysis/propranolol_esp_dsv2025/ready_for_discovery_studio/` 및 `analysis/propranolol_esp_dsv2025/outputs/`
- PM7/CHARGES 원본: `analysis/mopac_charges_20261218/outputs/`
- EPI 원시응답 및 실행 메타데이터: `results/propranolol/raw/epi_websuite_propranolol_20261219_*`
- 원자별 PM7 전하 CSV 복사본: `mopac_atom_charges_PM7_20261219.csv`
- 분자별 MOPAC 요약 CSV 복사본: `mopac_molecule_summary_PM7_20261219.csv`
- 복사한 CHARGES 입력·출력, PM7 OPT AUX 입력·출력·AUX/ARC, 실행 상태: `raw/mopac_verified_20261219/`
- 현재 DSV 설정 증거 캡처(ESP 그림 아님): 위에 열거한 `dsv_*_not_ESP_20261219.png` 파일

## 6. 직접 수행할 작업

현재 확인된 Desktop DSV를 ESP 결과로 제출하지 마세요. ESP를 실제로 시각화하려면 각 구조의 SDF와 대응 GRD를 Discovery Studio에서 열고 Surface 탭의 `By grid`를 활성화해 해당 격자를 선택해야 합니다. 이어서 두 구조 모두 같은 표면 종류, 권장 색 범위 −0.20~+0.20 a.u. 및 0 중심, 방향·배율을 맞추고 범례를 켜 PNG로 저장하세요. 저장 전에 해당 `.grd`가 선택되고 `By grid`가 활성화된 것을 확인해야 합니다.