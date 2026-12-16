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

## 상위 조건 결과

| 단계 | Parrot 상위 조건 | Parrot 점수 |
|---|---|---:|
| 1. 아미노 케톤 → 아미노 알코올 | NaBH₄, 메탄올 | -1.5630 |
| 2. 아미노 알코올 + p-fluorobenzotrifluoride → fluoxetine | NaH, DMSO | -1.3494 |

Parrot은 상위 15개 조건 조합을 출력합니다. `scores`는 모델의 ranking score이며 확률이나 수율이 아닙니다. 촉매는 두 단계 모두 비어 있고 반응 온도는 이 설정으로 예측하지 않았습니다. 모델 제안은 실험 조건으로 검증된 값이 아닙니다.

