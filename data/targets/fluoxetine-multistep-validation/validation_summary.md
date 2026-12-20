# 2단계 타깃 파이프라인 재현 검증

## 목적

아스피린 1단계 예시만으로 확인됐던 입력·경로·조건·수율 helper 연결을 라세미체 플루옥세틴 2단계 경로로 다시 확인했다. 이 검증은 파일 흐름과 모델 추론이 이어지는지 확인하며, 예측의 실험적 타당성을 검증하지 않는다.

## 실행 결과

- 타깃 SMILES를 RDKit으로 검증하고 canonical isomeric SMILES와 구조 그림을 생성했다.
- AiZynthFinder가 100회 탐색에서 solved route 37개를 찾았고, 선택 경로 0은 2단계이며 말단 출발물질 2개 모두 설정된 ZINC stock에 기록돼 있었다.
- 경로 helper가 단계 순서대로 반응 SMILES와 경로 그림을 만들었다.
- ASKCOS는 두 단계 각각 원본 조건 후보 5개, Parrot은 각각 15개를 반환했다.
- RXN Yields는 두 단계 각각 표준화 점수를 반환했다. 값은 백분율이 아니며 학습 범위 적합성을 보장하지 않는다.
- 새 추론 점수가 기존 저장 결과와 처음 달랐던 원인은 두 번째 반응의 반응물 순서였다. RDKit canonical isomeric SMILES로 반응물을 정규화하고 순서를 고정한 뒤 Parrot, ASKCOS, RXN Yields를 다시 실행하자 기존 결과와 일치했다. 정규화 규칙은 `src/extract_aizynth_route.py`에 반영했다.

## 해석과 한계

AiZynthFinder 경로는 `is_solved: true`이지만 두 단계의 reaction classification은 `Unrecognized`다. 이는 경로 탐색 실패가 아니라 템플릿 분류 라벨 한계이므로, 경로 구조와 반응 타당성 검토를 별도로 기록한다.

ASKCOS·Parrot 점수는 조건 순위값이다. RXN Yields 점수는 표준화 회귀 출력이며, 정확한 훈련 분할 scaler가 없어 퍼센트 수율로 바꾸지 않았다. 모델 추론 성공과 예측값을 보고 가능한 실험 수율로 채택하는 판단은 구분한다.

실행 상태, 버전, 설정, 입력·출력은 같은 폴더의 `manifest.json`에 기록했다.
