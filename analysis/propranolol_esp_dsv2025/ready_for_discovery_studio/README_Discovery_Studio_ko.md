# Discovery Studio용 Propranolol ESP 파일

## 준비된 구조와 파일

- 중성형: `neutral\propranolol_neutral_ESP.sdf` + `neutral\propranolol_neutral_AM1_ESP.grd`
- 양성자화형: `protonated\propranolol_protonated_ESP.sdf` + `protonated\propranolol_protonated_AM1_ESP.grd`
- 설정과 계산 요약: `visualization_settings.json`
- 원시 MOPAC 결과와 원래 표면점: 각 구조 폴더의 `*_MOPAC.out`, `.arc`, `.mop`, `.esp`, `*_ESP_points.csv`

두 구조는 같은 R 입체형으로 맞췄고 같은 좌표 격자를 사용합니다. 중성형은 C16H21NO2, 총전하 0이고 양성자화형은 C16H22NO2+, 총전하 +1입니다.

## ESP 데이터의 출처와 격자 변환

MOPAC v23.2.5에서 `AM1 OPT ESP POTWRT AUX` 계산을 수행했습니다. GRD는 MOPAC의 원시 3D cube 출력이 아니라 MOPAC이 계산한 실제 ESP 표면점(.esp)을 0.35 Å 정규 격자에 k=8 최근접 점 역거리제곱 가중법으로 보간한 Discovery Studio 호환 Insight II grid입니다. 원래 ESP 표면점은 CSV와 ESP 파일로 함께 제공합니다. 이 보간 격자를 임의의 색칠 데이터나 MOPAC 원자전하로 대체하지 마세요.

## Discovery Studio에서 각각 열기

1. Discovery Studio Visualizer를 실행합니다.
2. `File > Open`에서 중성형 SDF를 엽니다.
3. 다시 `File > Open`을 눌러 같은 폴더의 중성형 `.grd`를 엽니다. 파일 형식 목록에 보이지 않으면 파일 이름 입력란에 전체 `.grd` 경로를 입력하거나 파일 형식을 모든 파일로 바꿉니다.
4. 중성형 분자 뷰를 활성화하고 `Structure > Surface > Add...`를 선택해 분자 표면을 만듭니다.
5. `View > Display Style... > Surface` 탭에서 `Solvent` 표면을 선택하고 probe radius를 `1.4 Å`로 맞춥니다.
6. Coloring에서 `By grid`를 선택하고 `propranolol_neutral_AM1_ESP` 격자를 지정합니다. `Legend`를 켜고 `Colors...`를 열어 공통 범위와 diverging 색상표를 설정한 뒤 적용합니다.
7. 양성자화형도 별도 문서/창에서 같은 순서로 열고 `propranolol_protonated_AM1_ESP` 격자를 선택합니다.

도움말 버전에 따라 표면 추가 직후 `View > Display Style...` 또는 화면의 Display Style 패널에서 같은 설정에 접근할 수 있습니다. 색칠 기준은 `By grid`여야 합니다. `Interpolated Charge`, `Atom Charge`, 또는 `Electrostatic potential` 기본 색칠을 택하면 MOPAC ESP grid를 적용한 결과가 아닙니다.

## 두 구조를 같은 색 범위로 비교

각 구조에서 `Colors...`의 Min/Max를 모두 `-0.20` 및 `+0.20` MOPAC atomic units (Hartree/e)로 설정하고, 0이 가운데 오도록 같은 Red-White-Blue와 같은 밴드 수를 사용합니다. 양쪽에서 표면 종류(Solvent), probe radius(1.4 Å), 불투명도, 분자 방향, 배율, 배경과 범례 표시를 동일하게 유지합니다. 양성자화형의 계산된 표면점은 최대 약 +0.192 a.u.에 이릅니다. 자동으로 각 데이터 최대·최소에 맞춘 개별 색 범위를 쓰면 색을 직접 비교할 수 없습니다.

`By grid` 격자 값과 색상 범례는 MOPAC ESP 기반의 격자 값을 표시합니다. 프로그램의 자체 `Electrostatic potential` 옵션은 문서상 부분 원자전하를 표면에 보간하는 별도 방법이므로 혼동하지 마세요.

## 비교 화면 저장

두 구조를 같은 방향과 배율로 맞추고 각 구조를 PNG로 따로 저장합니다. `File > Save As...`를 선택하고 `Files of Type`에서 `Image Files (*.png, *.jpg, *.jpeg, *.bmp)`를 고른 뒤 파일명을 각각 `propranolol_neutral_ESP.png`, `propranolol_protonated_ESP.png`로 지정합니다. 저장 대화상자에서 이미지 크기를 정하고 저장합니다. 범례가 이미지 안에 보이는지 확인합니다. 두 분자를 나란히 한 이미지로 만들려면 각 창을 별도 PNG로 저장한 다음 이미지 편집기에서 나란히 배치하되 범례를 모두 유지합니다.

## 실행 확인 범위

현재 컴퓨터에서 Discovery Studio Visualizer 2025가 설치되어 실행 중이며, 중성형 SDF를 명령행 입력으로 연 상태를 확인했습니다. 이 작업에서는 SDF/GRD 조합을 GUI에서 열고 표면을 실제 적용한 최종 렌더를 확인하지 못했으므로, GRD 로드·표면 색칠의 GUI 성공 여부는 미검증입니다. 파일 제공 형식과 위 메뉴 절차는 설치된 Discovery Studio 로컬 도움말의 GRD, surface display style, color mapping, image export 설명에 근거합니다.
