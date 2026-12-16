# 목표 물질 후보 간 빠른 모델 적합성 확인

물질을 바꿀지 결정하기 전에 AiZynthFinder USPTO policy와 ZINC stock으로 fluoxetine, aspirin, acetaminophen, ibuprofen을 동일한 기본 탐색 설정에서 빠르게 비교했다. 이 탐색은 최종 경로 검증이 아니라 출발 후보의 모델 해결 가능성과 경로 복잡도를 비교하기 위한 사전 점검이다.

| 물질 | AIzynthFinder 결과 | 경로 복잡도/판정 |
|---|---|---|
| Racemic fluoxetine | solved route 37/109; 2단계 top route; stock precursor 2/2 | 다단계 분석에 유용하고 route 후보가 존재 |
| Aspirin | solved route 36/46; 1단계 top route; stock precursor 2/2 | 매우 단순한 acylation 1단계로 과제의 경로 다양성은 제한적일 수 있음 |
| Acetaminophen | solved route 23/46; 1단계 top route; stock precursor 2/2 | 매우 단순한 acylation 1단계 |
| Ibuprofen | solved route 0/145; top search가 6단계, 말단 stock 4/5 | 이 설정에서 완결 경로를 못 찾음 |

Aspirin과 acetaminophen에 조건·수율 모델도 같은 esterification/acylation 형식 입력을 시험했다. RXN Yields 점수의 전체 milligram 통계 기반 근사 환산값은 aspirin 57.91%, acetaminophen 62.48%였다. 이 값은 exact scaler가 아닌 같은 근사이며 실험값이 아니다. Parrot/ASKCOS 조건 출력도 일부에 물만 있거나 실험 조건과 구별되는 제안이 있어 최종 적합성을 증명하지 않는다.

따라서 현재 확인 범위에서는 물질 변경이 핵심 수율 문제를 자동으로 해결한다고 보기 어렵다. fluoxetine은 2단계 경로와 p-chloro 문헌 대안을 갖고 있어 더 풍부한 비교 자료를 제공한다. Aspirin/acetaminophen은 모델이 쉽게 풀지만 사실상 한 단계라 다양성이 낮고, ibuprofen은 사용한 AiZynth 설정에서 경로를 완결하지 못했다. fluoxetine 유지가 현재 프로젝트 목표에 더 잘 맞는다는 잠정 판단이다.

원본 탐색 출력: `candidate_aspirin.json`, `candidate_acetaminophen.json`, `candidate_ibuprofen.json`; 조건·수율 입력/출력은 `data/inputs/candidate_acylation_reactions.txt`, `data/results/parrot/candidate_acylation_conditions.csv`, `data/results/askcos_context/candidate_acylation_conditions.json`, `data/results/rxn_yields/candidate_acylation_yield_scores.json`에 보존한다.
