# DRFP: 적용 범위 확인

[DRFP](https://github.com/reymond-group/drfp)는 반응 SMILES를 fingerprint로 바꾸는 방법입니다. 수율 예측에는 이 지문을 입력으로 학습된 회귀 모델이 추가로 필요합니다.

현재 저장된 `drfp/notebooks/buchwald_hartwig_model.pkl`은 Buchwald–Hartwig 데이터용 XGBoost 모델로, 두 플루옥세틴 반응과 도메인이 다릅니다. 체크포인트를 현재 설치된 XGBoost 3.2.0 환경에서 불러오는 과정도 직렬화 호환 오류로 실패했습니다. 따라서 이 파일을 플루옥세틴 수율 모델로 사용하거나 출력값을 의미 있는 수율로 보고하지 않습니다.

플루옥세틴 반응에 DRFP 수율 예측을 추가하려면 적절한 수율 라벨이 있는 반응 데이터로 DRFP fingerprint 회귀기를 학습·검증하거나, 해당 반응 유형에 맞는 공개 체크포인트와 호환 환경을 확보해야 합니다. 데이터 분할 성능과 적용 범위를 확인한 뒤 사용합니다.
