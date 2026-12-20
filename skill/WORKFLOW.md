# 새 물질 입력부터 보고서까지: 실행 안내

이 파일은 `skill/SKILL.md`와 함께 사용한다. Skill 파일은 보고서 작성 규칙이며, 분자 예측 자체는 별도로 설치된 모델·가중치·데이터가 있어야 실행할 수 있다. 이 저장소의 모델 정보는 `models/`, 일반 입력 처리 코드는 `src/`에 있다.

## 1. 사용자 입력과 작업공간

최소 입력은 물질명과 SMILES다. 가능하면 염/중성형, 입체화학 범위, 출처도 함께 받는다.

Start from `skill/input_template.json` and replace each placeholder. Do not use an example molecule as a default target.

입력 구조를 RDKit으로 검증하고 새 물질별 폴더를 만든다. 기존 물질의 결과 폴더를 다른 물질에 재사용하지 않는다.

```powershell
conda run -n aizynth-course python src/prepare_target.py `
  --input data/targets/example_input.json `
  --output-dir data/targets/example
```

`example_input.json`은 위 스키마의 사용자 원본 JSON이다. 준비 단계 출력은 `input.json`과 `target_structure.png`다. invalid SMILES면 중단하고 구조를 임의로 고치지 않는다.
준비가 끝난 뒤 `Copy-Item skill/manifest_template.json data/targets/example/manifest.json`으로 실행기록 초안을 만들고 실제 버전·설정·상태로 채운다.

저장소 바깥에서 Skill을 재현하려면 먼저 `https://github.com/20251264/organic-synthesis`를 clone하고 저장소 루트에서 명령을 실행한다. 그 다음 모델별 `models/*.md`에 기록된 환경·checkpoint·외부 자산을 준비한다. 코드만 clone해도 대형 모델 가중치와 stock 데이터가 자동으로 제공되는 것은 아니다.

## 2. 경로 예측과 반응 단계 변환

AiZynthFinder 모델 자산(config, expansion/filter policy, stock)이 준비된 경우에만 경로를 실행한다. 설정 파일의 검색 파라미터를 확인해 함께 기록한다.

```powershell
conda run -n aizynth-course python src/run_aizynthfinder.py `
  --smiles "<input.json의 target_smiles_canonical>" `
  --config "<로컬 config.yml 경로>" `
  --output data/targets/example/aizynthfinder/routes.json

conda run -n aizynth-course python src/extract_aizynth_route.py `
  --input data/targets/example/aizynthfinder/routes.json `
  --output-dir data/targets/example/route

conda run -n aizynth-course python src/render_route.py `
  --input data/targets/example/route/route_steps.json `
  --output data/targets/example/route/route.png
```

두 번째 명령은 선택한 첫 경로가 `is_solved: true`일 때 정방향 반응 SMILES를 단계별로 만든다. 다른 경로를 검토할 때는 `--route-index`를 지정하고, 채택 경로와 이유를 별도 기록한다. 미해결 경로는 진단 용도로만 추출할 수 있으며 조건·수율 예측에 완결 경로인 것처럼 사용하지 않는다.

생성물은 `route/route_steps.json`, `route/reaction_smiles.txt`다. 파일에는 단계별 반응 SMILES, 원본 route index, stock 판정, AiZynthFinder policy score/classification이 들어간다. Policy score는 수율이 아니다. 설정한 stock의 판정은 실제 구매 가능성을 뜻하지 않는다.

## 3. 조건 예측

선택 경로의 `reaction_smiles.txt`를 Parrot과 ASKCOS Context Recommender에 각각 입력한다. 두 모델 출력은 별도 폴더에 원본 그대로 보존한다.

ASKCOS 로컬 서비스가 실행 중이면:

```powershell
conda run -n context_recommender_py38 python src/run_askcos_conditions.py `
  --input data/targets/example/route/reaction_smiles.txt `
  --output-dir data/targets/example/askcos_context
```

별도 주소/포트면 `--endpoint`를 지정한다. ASKCOS가 실행되지 않거나 모델 자산이 없으면 해당 모델을 `실행 불가`로 기록하고 대체 모델의 출력을 ASKCOS 결과로 표시하지 않는다.

Parrot 설치·체크포인트·환경은 `models/parrot.md`를 따른다. config와 dataset 경로가 상대경로이므로 Parrot 저장소 디렉터리에서 실행한다. PowerShell에서는 `Push-Location Parrot`을 한 뒤 해당 문서의 inference 명령을 실행하고 `Pop-Location`으로 복귀한다. `<target-slug>`을 실제 작업 폴더명으로 바꾼다. 실행 전에 출력 폴더를 만들고, checkpoint와 config를 manifest에 기록한다. Parrot checkpoint나 dataset이 없으면 실행하지 않았다고 기록한다.

## 4. 수율 예측

`src/predict_yield.py`는 임의의 반응 SMILES 목록을 받는다.

```powershell
conda run -n yields_py38 python src/predict_yield.py `
  --checkpoint "<호환되는 체크포인트 경로>" `
  --input data/targets/example/route/reaction_smiles.txt `
  --output data/targets/example/rxn_yields/predictions.json
```

- 출력에 `predicted_standardized_yield`만 있으면 퍼센트 수율이 아니다. 수율로 바꾸려면 그 체크포인트의 정확한 훈련 분할에서 계산한 평균·표준편차를 사용해 `--scaler-json`을 지정한다.
- 정확한 scaler가 없을 때는 표준화 점수만 보존한다. 별도 공개 집계 통계로 환산하면 파일과 보고서에 `근사치`라고 표시하고, 실험 수율과 구별한다.
- 반응 유형/입력 성분이 체크포인트 학습 범위와 맞지 않으면 숫자를 단계 수율로 채택하지 않는다.
- DRFP는 fingerprint만으로 수율을 예측하지 않는다. 해당 반응 영역에서 학습·검증된 회귀기와 독립 평가가 없으면 `적용 가능한 DRFP 수율 결과 없음`으로 기록한다.

## 5. 다른 경로 모델과 보조 분석

SynthEx는 별도 LLM 설정과 외부 API가 정상 동작할 때 선택적으로 실행한다. 실행하지 않았거나 유효 route를 생성하지 못했다면 상태와 오류를 남긴다. MOPAC, EPI Suite, Discovery Studio, 다른 harness도 실제 실행한 입력·버전·조건·결과만 보고한다. 플루옥세틴의 기존 결과를 새 타깃의 결과로 재사용하지 않는다.

## 6. 결과물 계약

각 입력 타깃의 폴더를 분리하고 다음을 남긴다.

```text
data/targets/<target-slug>/
  input.json
  target_structure.png
  aizynthfinder/routes.json
  route/route_steps.json
  route/reaction_smiles.txt
  route/route.png
  askcos_context/step*.json, manifest.json
  parrot/predictions.csv
  rxn_yields/predictions.json
  manifest.json
```

`manifest.json`에는 실행 날짜, 모델 저장소·버전/커밋, checkpoint·설정/stock, 실행 환경, 입력·출력 파일, `succeeded`/`failed`/`not_run` 상태와 짧은 오류 원인을 기록한다. 결과값은 가능한 한 모델 원본과 구분된 파생 결과로 저장한다. 해당 모델을 실행할 수 없는 경우 빈 결과나 추정값을 만들지 말고, 사유를 manifest에 남긴다.

## 7. Solar Mini 보고서 작성

모델별 원본 결과와 manifest를 준비한 다음 `skill/SKILL.md`의 보고서 지침을 적용한다. Solar Mini가 새 물질의 model output이나 외부 모델 접근 없이 Skill만 받은 경우, 화학 예측을 수행했다고 꾸며내지 않는다. 확보된 자료로 부분 보고서를 작성하고 `미실행/미제공` 항목과 필요한 파일을 명시한다. 모델별 출력이 없으면 해당 물질에 대한 합성 경로·조건·수율을 임의로 생성하지 않는다.

최종 문서에는 실제 보고서 작성 모델을 `Solar Mini 4.5 (solar-mini-4-5)`로 표기한다. 보고서는 프로젝트 결과가 확정된 뒤 한 번 생성하며, 중간 Skill 수정 단계에서는 재생성하지 않는다.
