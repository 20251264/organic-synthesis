# 추가 분석 및 다단계 검증 요약

## 다단계 실행 검증

- 입력 구조는 RDKit으로 검증했다. AiZynthFinder가 완결된 2단계 경로를 찾았고, 선택 route의 시작물질 2개는 설정된 ZINC stock에서 확인됐다.
- 두 단계 모두 ASKCOS가 조건 후보 5개씩, Parrot이 15개씩 반환했다. Parrot 상위 조합은 1단계 NaBH₄/MeOH, 2단계 NaH/DMSO였다. ASKCOS 2단계 상위 조합도 NaH/DMSO였고 337.98 K를 제시했다. 이는 후보 순위이며 최적 실험 조건 또는 성공 확률로 검증된 결과가 아니다.
- RXN Yields가 두 단계 모두 추론값을 반환했다. 값은 표준화 점수이고 백분율 수율이 아니다. 모델 도메인과 scaler가 맞지 않으므로 최종 수율로 채택하지 않았다.
- 반응 성분 순서를 canonical isomeric SMILES 기준으로 고정한 뒤 조건·수율 모델을 다시 실행했다. 이 처리로 RXN Yields 입력 순서에 따른 재현성 차이를 제거했다.

## EPA EPI Suite 물성 추정

중성 free-base canonical SMILES를 EPA EPI Suite web beta API에 제출했다. 값은 모두 **추정값**이다.

| 항목 | 추정값 | 모델 |
|---|---:|---|
| 녹는점 | 105.27 °C | MPBPWIN 1.44 |
| 끓는점 | 347.23 °C | MPBPWIN 1.44 |
| 증기압 (25 °C) | 0.00336 Pa | MPBPWIN 1.44 |
| log Kₒw | 4.648 | KOWWIN 1.68 |
| 수용해도 | 11.83 mg/L (WSKOWWIN 1.43), 0.958 mg/L (WATERNT 1.0) | 두 모델 추정치 간 차이 큼 |
| Henry 상수 | 8.90 × 10⁻⁸ atm·m³/mol | HENRYWIN |
| log Koc | 4.971 | KOCWIN |

두 용해도 모델이 약 12배 차이 나므로 단일 수용해도 값으로 단정하지 않는다. EPI Suite 값은 실측값이 아니며, 이 결과만으로 실온에서의 고체/액체 상태나 반응 혼합물 내 용해 상태를 확정할 수 없다. 요청과 무관한 ECOSAR surfactant/polymer 모듈 8개는 해당 입력 요건이 없어 오류를 반환했으며, 위 물성 예측은 정상 반환됐다.

## 3D 구조 및 반응 중심 접근성 스크리닝

RDKit ETKDGv3로 각 분자의 conformer 30개를 만들고 MMFF94s로 각각 최소화했다. 평균 SASA는 분자별 30개 conformer 전체에서 계산했다. 120개 conformer를 담은 SDF를 Discovery Studio Visualizer에 열어 플루옥세틴 3D 구조를 표시했다. 최소 에너지 conformer 4개만 담은 별도 SDF도 생성했으나 DS에서 열어 확인하지 않았다. 숫자 SASA는 RDKit FreeSASA 계산값이다.

| 구조/중심 | 평균 원자 SASA (Å²) | 관찰 |
|---|---:|---|
| Step 1 amino ketone의 carbonyl C | 4.43 | 인접 원자와 입체 배치 때문에 국소 노출이 제한된 편 |
| Step 2 amino alcohol의 O | 23.67 | 생성·최소화한 conformer 30개의 평균에서 상대적으로 노출 |
| Step 2 aryl fluoride의 ipso C | 3.08 | 방향족 탄소 중심은 주변 고리와 F 때문에 노출 면적이 작음 |
| Step 2 aryl fluoride의 F | 64.94 | leaving group 원자는 표면에 노출 |

SASA는 고립 분자의 conformer 기반 표면 지표다. 반응물 간 접근 거리, 전이 상태, 용매·염기·이온쌍, 방향족 치환 반응의 활성화 에너지를 계산하지 않았으므로, 반응 가능성이나 속도를 입증하지 않는다. Discovery Studio Visualizer에서는 120개 conformer SDF의 3D 구조를 표시해 시각적으로 확인했고, 접근성 수치는 RDKit에서 계산했다. 별도 최소 에너지 conformer 4개 SDF는 생성했지만 프로그램에서 열어 확인하지 않았다.

## 모델 실패처럼 보이는 결과를 해석하는 기준

1. AiZynthFinder의 route는 solved지만 template label이 `Unrecognized`다. 탐색 실패와 반응 분류 실패를 분리한다.
2. 조건 모델의 출력은 후보 순위다. 환원 반응에서 환원제가 빠진 후보 등 화학적으로 불완전한 조합은 원본을 보존하고 통합 결론에서 배제 근거를 설명한다.
3. RXN Yields와 DRFP는 수치가 나와도 도메인·척도·학습 분할이 맞는지 확인한다. 맞지 않으면 보고 수율로 쓰지 않는다.
4. 유효 경로를 내지 못한 모델은 입력/실행 오류와 모델 예측 실패를 분리하고, 타당한 경로를 만든 것처럼 고쳐 쓰지 않는다. 문헌 검증 조건을 별도 근거로 사용해 통합안을 보완한다.

## 재현 파일

- 모델 및 실행 설정: `manifest.json`
- 모델 원본 결과: `aizynthfinder/`, `route/`, `askcos_context/`, `parrot/`, `rxn_yields/`
- EPI Suite 원본·요약: `episuite/episuite_web_result.json`, `episuite/episuite_summary.json`
- 3D 좌표 및 표면 지표: `discovery_studio/fluoxetine_route_conformers.sdf`, `discovery_studio/representative_conformers.sdf`, `discovery_studio/accessibility_metrics.csv`, `discovery_studio/accessibility_metrics.json`
- 실행 스크립트: `src/run_episuite_analysis.py`, `src/analyze_3d_accessibility.py`
