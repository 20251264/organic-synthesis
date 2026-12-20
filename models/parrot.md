# Parrot: 모델 정보와 실행 기록

## 모델

- 저장소: [wangxr0526/Parrot](https://github.com/wangxr0526/Parrot)
- 로컬 소스 커밋: `0fb2325567e21011589641544e32427c8244e2a9`
- 실행 설정: `Parrot/configs/config_inference_use_uspto.yaml`
- 체크포인트: `Parrot/outputs/Parrot_train_in_USPTO_Condition_enhance`
- 환경: Conda `parrot_py39`, Python 3.9, PyTorch 1.13.1 CPU, Transformers 4.18.0, NumPy 1.26.4
- 반응 온도 예측: 설정에서 꺼져 있음 (`use_temperature: false`)
- 결과: `data/results/parrot/fluoxetine_conditions.csv`
- 입력 반응 SMILES: `data/inputs/fluoxetine_reactions.txt`

새 타깃에도 forward reaction SMILES 입력 형식을 사용한다. 타깃별 경로 변환과 일반 실행 흐름은 [`skill/WORKFLOW.md`](../skill/WORKFLOW.md)에 있다. Parrot 코드, 설정, 호환 checkpoint가 설치되어야 하며 GitHub 저장소만으로 가중치를 재현할 수 있다고 가정하지 않는다.

새 입력 파일 실행 예시(Parrot 저장소 폴더에서 실행; 데이터·모델 경로가 상대경로로 설정됨):

```powershell
conda run -n parrot_py39 python inference.py `
  --config_path configs/config_inference_use_uspto.yaml `
  --input_path ../data/targets/<target-slug>/route/reaction_smiles.txt `
  --output_path ../data/targets/<target-slug>/parrot/predictions.csv `
  --num_workers 1 --inference_batch_size 1 --gpu -1
```

## 상위 조건 결과

| 단계 | Parrot 상위 조건 | Parrot 점수 |
|---|---|---:|
| 1. 아미노 케톤 → 아미노 알코올 | NaBH₄, 메탄올 | -1.5630 |
| 2. 아미노 알코올 + p-fluorobenzotrifluoride → fluoxetine | NaH, DMSO | -1.3494 |
| 대안: 아미노 알코올 + p-chlorobenzotrifluoride → fluoxetine | NaH, DMF | -1.0490 |

Parrot은 상위 15개 조건 조합을 출력합니다. `scores`는 모델의 ranking score이며 확률이나 수율이 아닙니다. 촉매는 두 단계 모두 비어 있고 반응 온도는 이 설정으로 예측하지 않았습니다. 모델 제안은 실험 조건으로 검증된 값이 아닙니다.

## p-chloro 문헌 대안 입력 결과

입력: `CNCCC(O)c1ccccc1.Clc1ccc(C(F)(F)F)cc1>>CNCCC(Oc1ccc(C(F)(F)F)cc1)c1ccccc1`

결과 파일: `data/results/parrot/fluoxetine_p_chloro_conditions.csv`

Top-1은 NaH/DMF, Top-2는 NaH/DMSO, Top-3는 t-BuOK/DMSO였다. 특허 대안 조건인 t-BuOK/NMP와 비교할 때 염기 종류는 상위 후보에서 재현됐지만 용매는 다르다. Parrot 점수는 조건 순위 점수이지 성공확률·수율이 아니며 온도도 출력하지 않는다.

## N,N-dimethyl 대안 경로

세 단계 입력은 `data/inputs/fluoxetine_n_demethylation_route.txt`, 결과는 `data/results/parrot/fluoxetine_n_demethylation_route.csv`에 있다.

| 단계 | Top-1 조건 | 점수 | 검토 |
|---|---|---:|---|
| tertiary amino ketone 환원 | NaBH₄ / MeOH | -1.4400 | 조건 후보 |
| p-F O-arylation | NaH / DMF | -1.6741 | fluoxetine p-F 단계에서 DMSO 대신 DMF를 제안 |
| N-demethylation 형식 입력 | NH₃ / MeOH | -2.7580 | 입력 반응에 절단 시약·부산물이 없어 조건 근거로 채택하지 않음 |

온도는 예측하지 않았으며 점수는 순위값이다.

