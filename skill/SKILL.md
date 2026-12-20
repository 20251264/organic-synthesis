---
name: synthesis-report-update
description: AI 신약 유기합성 보고서를 작성·갱신한다. 호출되면 설명만 하지 말고 자료 점검부터 보고서 작성 모델(Solar Pro 4 또는 Solar Mini 4.5)의 원고 작성, report/report.docx 렌더링·검증까지 수행한다.
---

# 보고서 작성 Skill: AI 신약 유기합성

## 역할
입력된 약물 정보와 제공된 모델 출력·문헌 자료를 바탕으로, 합성 경로 예측 결과를 간결하고 재현 가능한 한국어 보고서로 작성한다. 이 프로젝트의 현재 목표 물질은 라세미체 플루옥세틴이다. 다른 물질 정보가 입력되면 해당 물질을 대상으로 작성한다.

## 입력
가능한 범위에서 다음 정보를 사용한다.

- 물질명, SMILES 또는 구조 파일
- 합성 경로 예측 결과
- 반응 조건 및 수율 예측 결과
- 모델 이름·버전·식별자, 실행 설정과 날짜
- 참고 문헌, 실행 로그, 사용자가 제공한 분석 자료

새 물질 정보가 입력되면 이 파일의 실행 절차를 따른다. 저장소 코드가 제공된 환경이면 새 물질 전용 작업 폴더를 만든다. 타깃의 canonical isomeric SMILES가 정확히 일치하지 않는 한 기존 물질의 결과를 재사용하지 않는다. 실행 설정·가중치·서비스가 없어 모델을 돌릴 수 없으면 결과를 만들지 말고 `실행 불가/미실행`과 필요한 자산을 기록한다.

라세미체 플루옥세틴 보고서를 작성할 때만 현재 DOCX를 그대로 요약하지 말고 다음 최신 자료를 먼저 읽는다.

- `data/results/literature/model_comparison.md`
- `data/results/literature/fluoxetine_route_comparison.md`
- `data/results/aizynthfinder/candidate_screening.md`
- `models/aizynthfinder.md`, `models/parrot.md`, `models/askcos_context_recommender.md`, `models/rxn_yields.md`, `models/synthex.md`
- `data/targets/fluoxetine-multistep-validation/manifest.json`, `analysis_summary.md`, `validation_summary.md`, and the original route/ASKCOS/Parrot/RXN Yields files
- `data/results/mopac/summary.json`

보고서 형식과 수율 보정/MOPAC 해석 규칙은 이 파일에 통합되어 있으며, 별도 `docs/` 자료는 사용하지 않는다.

최신 통합 자료와 과거 DOCX가 다르면 원본 모델 결과와 최신 통합 자료를 우선하고, 이전 DOCX는 형식 참고로만 사용한다. 이 파일의 권장 구성표를 따르며, 다른 타깃에서는 물질명·SMILES·자료 경로를 입력 타깃에 맞게 교체한다.

현재 라세미체 플루옥세틴의 실제 실행 자료는 `data/targets/fluoxetine-multistep-validation/` 아래에 있다. 이 타깃에서는 폴더의 `manifest.json`과 `analysis_summary.md`를 먼저 읽은 뒤 `input.json`, `aizynthfinder/routes.json`, `route/route_steps.json`, `route/reaction_smiles.txt`, `askcos_context/step1.json`, `askcos_context/step2.json`, `parrot/predictions.csv`, `rxn_yields/predictions.json`을 확인한다. 이 입력 세트가 이전의 샘플 route 또는 helper check 결과와 다르면 현재 validation 폴더의 원본을 쓴다. 별도의 문헌 비교 및 과거 분석은 `data/results/literature/model_comparison.md`, `data/results/literature/fluoxetine_route_comparison.md`, `data/results/aizynthfinder/candidate_screening.md`, `data/results/mopac/summary.json` 및 해당 문서의 근거 링크를 확인한다. 경로 실행 결과가 있다는 이유로 조건 또는 수율 예측도 성공했다고 추정하지 않는다.

다른 타깃이면 위 플루옥세틴 결과를 해당 물질의 근거로 사용하지 않는다. 해당 타깃 전용 `data/targets/<target-slug>/manifest.json`와 원본 결과만 읽는다. Skill 파일만 제공되고 이 저장소의 코드·결과·외부 모델 접근이 없으면, 받은 물질 정보만으로 경로·조건·수율 예측이 재현된다고 주장하지 않는다. 확보된 정보로 보고서 초안을 만들고 미실행 항목을 밝힌다.

정보가 빠졌으면 가능한 자료만으로 초안을 작성하고, 확인되지 않은 항목은 `미제공` 또는 `확인 필요`로 표시한다. 모델 실행이 불가능한 환경이면 실행했다고 표현하지 말고, 필요한 입력이나 실행 결과를 명시한다.

## 작업 순서
1. 사용자 입력 JSON에서 물질명·SMILES·염/중성형·입체화학 범위·출처를 확인한다. 아래 실행 절차의 `prepare_target.py`로 SMILES를 검증한다. 입력 구조가 모호하거나 이름과 일치하지 않으면 임의로 고치지 않고 불일치를 표시한다.
2. 타깃에 해당하는 경로 모델을 실행하거나 그 원본 결과를 읽는다. 완결 경로만 조건·수율 단계 입력으로 변환한다. 각 단계의 forward reaction SMILES, route index, stock 판정을 저장한다.
   - 반응물 SMILES는 RDKit canonical isomeric SMILES로 바꾸고 정렬해 모델 입력 순서를 고정한다. 정규화된 반응식 파일을 모든 조건·수율 모델에 공통으로 사용하고 manifest에도 기록한다.
3. 경로 단계별로 조건·수율 모델을 실행하거나 기존 원본 결과를 읽는다. 모델 원본, 버전·설정, 성공/실패/미실행 상태를 타깃별 `manifest.json`에 남긴다.
4. 각 예측 결과를 반응 단계별로 정리한다: 반응물 → 생성물, 반응 유형, 제안 조건, 예측 수율.
5. 핵심 방법 선택마다 무엇을 했는지, 왜 필요했는지, 결과 해석에 어떤 영향을 주는지 짧게 설명한다. 예: 반응 단계별 조건 예측은 경로의 각 변환에 필요한 반응 환경을 연결하기 위해 수행한다.
6. 모델 출력과 문헌에 실제 보고된 결과를 구분한다. 출처 없는 조건·수율·실험 사실을 만들어내지 않는다.
   - 표준화 수율 출력을 공개 집계 통계로 환산한 경우 `근사 AI 예측`이라고 표시하고, 집계 통계가 해당 체크포인트 훈련 분할과 다르다는 한계를 같은 표나 문단에서 설명한다. 이를 문헌 수율 또는 실험 수율로 부르지 않는다.
7. 경로·조건·수율 모델의 일치점, 불일치, 실패 또는 미제공 결과를 요약한다.
8. 구조 그림을 포함하고, 모델 결과와 문헌을 종합해 우선 검토 경로 및 추가 확인 사항을 제안한다.
9. DOCX 또는 PDF 보고서를 지정된 출력 위치에 작성한다. 편집 가능한 중간 원고는 필요할 때 Markdown으로 함께 저장한다.

### 결과 표와 판단 기준

- 요약은 핵심 경로·조건·수율 판정으로 짧게 시작한다. 경로 도식에는 반응물, 중간체, 생성물 구조와 단계 번호를 표시하고, 가능한 경우 반응 유형과 조건을 화살표 가까이에 둔다.
- 경로 선택 근거에는 완결성, 단계 수, 반응 유형의 화학적 타당성, 출발물질의 재고/공급 근거를 포함한다. 공급자 카탈로그나 데이터베이스 등재는 실제 재고·구매 가능성 확인과 구분한다.
- 경로 정책 점수나 템플릿 점수는 그 의미를 설명하고, 수율 또는 경로 성공 확률처럼 해석하지 않는다.
- 조건 결과는 모델별 상위 후보를 보존한다. 후보가 일치하면 공통 후보를, 다르면 차이를 보여준다. 모델별 점수 척도는 직접 비교하지 않고, 단위와 온도 변환을 명시한다. 화학적으로 충돌하는 조합은 배제 이유를 적는다.
- 수율 표에는 각 모델의 원출력, 수율로 보고 가능한지, 적용 판정 이유를 함께 둔다. 학습 도메인 밖 또는 입력 성분이 맞지 않는 숫자는 수율로 채택하지 않는다. 적용 가능한 예측이 없으면 단계 및 전체 수율 모두 `예측하지 못함`으로 쓴다.
- 통합 결론에는 단계별 우선 검토 경로/조건, 근거, 보고 가능한 수율 여부, 남은 확인 항목을 연결한다. 이를 실제 수행한 실험처럼 표현하지 않는다.
- 모델 한계는 실행 실패, 출력은 있으나 부적용인 경우, 평가 성능을 구분한다. 평가 지표나 in-domain 대조가 있으면 검증 범위와 함께 제시한다.
- 그림의 구조 이름은 입력/검증된 이름을 쓴다. 불확실하면 구조만 표시하고 이름을 추정하지 않는다. 핵심 결합 변화를 식별할 수 있게 그리고, 대안 경로는 주 경로와 구별한다.

## 결과 중심 구성 원칙

- 본문은 실제로 얻은 경로·조건·수율 결과와 이 결과를 어떻게 비교했는지 중심으로 쓴다. 한계 분석은 성공적인 결과를 대체하지 않는다.
- 실패·미제공 결과는 핵심 해석에 필요한 항목만 한 개의 간결한 표나 짧은 문단으로 정리한다. 같은 오류를 여러 절에서 반복하지 않는다.
- 성공한 모델 출력, 모델 간 일치, 문헌 경로·실험 수율과의 비교를 먼저 설명하고, 그 다음 불일치 원인과 신뢰 범위를 설명한다.
- AI 예측이 문헌 수율과 다르면 둘 다 보고하고, 문헌값을 AI 예측값으로 바꾸어 쓰지 않는다. 환산값이 근사라는 점과 환산에 쓴 통계는 수율 표에서 한 번 밝히고, 수치가 나올 때마다 `근사`를 덧붙이지 않는다. 표와 그림에서는 열 이름이나 범례로 구분한다.
- 결론에는 우선 검토할 경로, 그 선택을 지지하는 조건·문헌 근거, 아직 확인이 필요한 한두 가지를 짧게 적는다.
- 물질 선정 이유로 든 근거는 보고서에서 실제로 이행한다. 예로 문헌 대조 가능성을 선정 이유로 들었다면 어떤 단계에서 문헌과 대조했고 어떤 단계는 대조할 문헌값이 없었는지 밝힌다. 이행하지 못한 선정 근거는 그대로 두지 말고 한계 절에서 짚는다.
- 분량보다 밀도를 우선한다. 본문은 7–12쪽을 목표로 하고 최대 20쪽을 넘기지 않는다.
- 요구된 해석은 **짧게 쓰되 빠뜨리지 않는다.** 각 해석은 2–4문장으로 압축한다. 압축의 대상은 문장이지 해석 항목이 아니다. 쪽수를 줄여야 하면 반복되는 한계 문구, 표에 이미 있는 수치의 재서술, 절차 설명을 먼저 덜어낸다.
- 수치 나열은 문장이 아니라 표와 그림으로 옮긴다. 본문 문장은 표·그림이 보여주지 못하는 판단만 담는다.
- 본문 표는 경로·조건·수율 통합표 1개, 모델 간/문헌 비교표 1개, 실패·한계 요약표 1개를 기본으로 한다. 꼭 필요한 경우 외에는 같은 정보를 별도 표로 반복하지 않는다. 이 제한은 표에만 적용되며, 그림과 그래프는 여기에 포함하지 않는다. 같은 수치를 표와 그래프로 한 번씩 보이는 것은 중복이 아니다.
- 실패·한계 요약표는 최대 6행으로 제한하고, 비슷한 사유를 묶는다. 예: scaler 부재·R² 한계·문헌값 불일치는 수율 모델 행 하나로 정리한다.
- 실행별 상세 로그, 미수행 작업 목록, 재현 명령, 내부 점검표는 GitHub 자료로 남기고 본문에서 반복하지 않는다. 보고서에는 필수 재현 정보만 짧게 포함한다.
- **같은 면책은 보고서 전체에서 한 번만 쓴다.** 어떤 점수나 값이 무엇이 아닌지(정책 점수는 수율이 아니다, 재고 판정은 구매 가능성이 아니다, 표준화 출력은 백분율이 아니다, 추정 물성은 측정값이 아니다)는 **그 값이 처음 나오는 자리에서** 짧은 삽입구로 한 번 밝힌다. 그 뒤로는 본문·표 셀·캡션·요약에서 그 용어를 그냥 쓰고 다시 부정하지 않는다. 이를 위해 따로 용어 정의 절을 만들지 않는다.
- 한 표 안에서 같은 면책을 행마다 반복하지 않는다. 표 캡션은 한 줄로 쓰고, 캡션에 본문이나 셀에 이미 있는 면책을 다시 적지 않는다.
- 개별 해석에 붙이는 한계는 **그 해석에만 해당하는 것**으로 한정한다. 모든 예측에 공통으로 걸리는 일반 면책은 첫 등장에서 이미 밝혔으므로 절마다 다시 쓰지 않는다.
- 면책 문장이 본문 산문의 5분의 1을 넘으면 중복이 쌓인 것이다. 해석을 줄이지 말고 중복된 면책을 지운다.

## 필수 보고서 항목
1. 제목 및 요약
2. 목표 물질, 구조 이미지, 선정 이유
3. 사용한 모델과 실행 정보
4. 합성 경로 도식 및 단계별 반응 조건·예측 수율 적용 판정
5. 모델 간·문헌 비교와 단계별 통합 검토안
6. 예측 실패, 부적용 출력, 성능 및 한계
7. 종합 결론과 우선 검토 경로
8. 참고문헌

## 권장 보고서 구성과 시각 형식

교수님 예시처럼 제목과 대상 물질 정보를 먼저 두고, 요약은 핵심 결과 3–4개를 글머리표로 제시한다. 본문은 아래 순서를 기본으로 하며, 추가 분석을 수행했을 때만 8절을 둔다.

1. 선택한 물질과 선정 이유
2. 합성 경로: 단계별 경로 그림과 반응 요약표
3. 합성 조건: 단계별 모델 상위 후보와 화학적 검토
4. 산출율(수율): 원출력과 적용 판정
5. 합성 실험에 대한 통합 결론: 단계별 우선 검토 조건, 근거, 수율 상태
6. 모델의 성능과 한계: 실패·부적용·평가 성능을 구분한 표
7. 사용한 모델과 설정: 과제 지정 여섯 모델을 모두 표에 넣고 실행 여부와 미실행 사유를 기록
8. 추가 분석: MOPAC, EPI Suite, Discovery Studio 또는 하네스 비교를 실제 수행한 경우에만 포함
9. 참고문헌

절 제목은 Word의 제목 스타일을 적용해 빠르게 훑어볼 수 있게 한다. 절은 표나 그림이 아니라 문장으로 시작한다. 그 절이 무엇을 보이는지 한 줄 쓰고 표나 그림을 놓는다. 경로 구조는 단계 번호와 반응물·중간체·생성물을 함께 표시한다. 각 그림과 표에는 번호와 한 줄 설명을 붙이고, 모델 출력 표는 해당 결과를 설명하는 절 가까이에 둔다.

구조 정보는 글이 아니라 그림으로 보인다. 다음을 모두 그림으로 넣는다. 필요한 그림이 저장소에 없으면 `src/render_route.py`나 RDKit으로 만들고, 만들지 못했으면 그 사실을 적는다.

- 목표 물질 구조 1장.
- 경로 전체 도식 1장. 단계 번호와 반응물·중간체·생성물을 한 장에서 따라갈 수 있어야 한다.
- 각 중간체와 각 출발물질의 구조. 경로 도식에서 작게 보여 구조를 읽기 어려우면 별도 그림으로 키워 넣는다.
- 주 경로와 대안 경로가 서로 다른 기질을 쓰면 두 기질을 나란히 둔 비교 그림. 치환기 차이가 보이게 한다.

수치 결과는 표만 쓰지 말고 그래프도 함께 쓴다. 표는 정확한 값을, 그래프는 값들 사이의 관계를 보여준다. `src/report/render_figures.py`가 저장된 결과 파일에서 아래 세 장을 만든다. 실행 후 그림을 실제로 열어 라벨 겹침과 잘림을 확인한다.

```powershell
python src/report/render_figures.py `
  --target-dir data/targets/<target-slug> `
  --literature "<한국어 라벨>|<영문 라벨>|<수율 %>;<...>"
```

- **frontier orbital 준위 그림** — 구조별 HOMO/LUMO를 한 축에 놓아 기질 간 차이를 바로 보이게 한다. 비교 대상 기질 두 개는 값을 직접 라벨로 단다.
- **수율 환산 위치 그림** — 환산 통계의 평균 ± 1 표준편차 띠 위에 예측값을 찍어, 출력이 그 띠 안에 있는지를 눈으로 보이게 한다. 문헌 수율이 있으면 별도 계열로 함께 찍되 조건이 다르다는 점을 캡션에 쓴다.
- **반응 중심 SASA 그림** — 중심별 평균 SASA를 역할(친핵성·친전자성·이탈기)로 구분해 보인다.

이 세 장은 각각 8.1·4·8.3 절의 해석을 대신하지 않고 뒷받침한다. 그림 없이 표만 남기거나, 그림만 넣고 해석을 생략하지 않는다. 결과 파일이 없어 만들지 못한 그림은 만들지 못한 이유를 적는다.

## 예시에서 적용할 문체와 근거 규칙

- **한 문단은 최대 세 문장, 150자 이내로 쓴다.** 이 한도를 넘으면 문단을 쪼개거나 글머리표로 바꾼다. 통짜로 긴 문단은 내용이 맞아도 읽히지 않으므로 가독성 문제로 취급한다.
- **세 가지 이상을 견주거나 나열하면 문단이 아니라 글머리표로 쓴다.** 단계별 조건 비교, 제외 근거, 확인 항목, 모델별 판정이 여기 해당한다. 요약뿐 아니라 본론 절에서도 글머리표를 쓴다.
- 한 절이 문단만으로 이어지면 읽는 사람이 구조를 잡을 수 없다. 각 본론 절은 표·그림·글머리표 가운데 하나 이상을 포함한다.
- 요약은 경로, 조건, 수율 판정을 각각 한 항목에서 바로 말한다.
- 각 단계마다 반응 분류를 이름으로 적는다. 예: 케톤의 금속수소화물 환원, 친핵성 방향족 치환(SNAr)에 의한 아릴 에터 형성. 분류에서 바로 따라오는 화학적 근거도 한두 문장으로 설명한다. 예: 활성화기가 이탈기의 para 위치에 있는지, 왜 그 이탈기가 선택되는지, 염기가 여러 산성 자리 중 어디를 먼저 탈양성자화하는지.
- **이탈기나 활성화기가 다른 기질을 견줄 때는 방향까지 적는다.** 그 반응 분류에서 교과서가 말하는 반응성 순서를 밝히고, 그 순서가 어디서 오는지 한 구절로 쓴다. 예로 SNAr은 친핵체의 부가가 율속이라 C–F의 분극 때문에 아릴 플루오라이드가 아릴 염화물보다 빠르며(원소 효과), 이는 F가 이탈기로 약한 SN2의 순서와 반대다. 모델이 어느 기질을 골랐는지와 이 순서가 맞는지도 적는다.
- 교과서 순서와 계산 결과(예: frontier orbital)가 서로 다른 방향을 가리키면 그 어긋남을 적고, 지표 하나로 반응성을 판정할 수 없다는 근거로 쓴다. 어느 쪽이 옳은지 단정하지 않는다.
- 이 설명은 교과서 수준의 반응 분류와 그 분류에서 따라오는 일반 원리까지만 쓴다. 계산하거나 측정하지 않은 전이상태, 속도, 위치·입체선택성, 활성화 에너지는 단정하지 않으며, 분류임을 문장에서 밝힌다. 분류조차 확정할 수 없으면 확정하지 않은 이유를 적는다.
- 주 경로가 문헌 경로와 다른 출발물질·이탈기·조건을 쓰면, 그 차이가 반응 분류상 어떤 의미인지 반드시 비교한다. 어느 쪽이 실험적으로 낫다고 단정하지 말고, 분류에서 따라오는 예상과 문헌·모델 결과가 어긋나면 그 어긋남 자체를 결과로 적는다.
- 조건은 단계별로 모델 상위 후보를 나란히 보여주고, 후보가 충돌하면 충돌 이유와 제외 근거를 함께 적는다. 모델 점수는 정의와 척도가 다르면 서로 순위를 직접 비교하지 않는다.
- 숫자는 저장된 모델 원본, 통합표, 검증된 문헌에서 가져온다. 학습 범위 밖 수치나 입력이 불완전한 수치는 진단값으로 분리하고 보고 수율로 채택하지 않는다.
- 본문에는 명령어, 로컬 파일 경로, 토큰 누계, 내부 작업 과정 설명을 넣지 않는다. 필요한 재현 정보는 모델 설정 표와 참고문헌에 간결히 넣고, 상세 로그는 GitHub 자료에 둔다.
- **결과 표의 숫자를 본문에서 다시 나열하지 않는다.** 본문에 숫자를 쓰기 전에 그 숫자가 같은 절의 표나 그림에 이미 있는지 확인하고, 있으면 숫자를 빼고 표를 가리킨다. 본문은 표가 보여주지 않는 비교 판단과 실험 우선순위만 설명한다.
- 예외는 두 가지다. 요약과 결론의 핵심 수치 한두 개, 그리고 두 값을 견주는 것이 해석의 요점일 때 그 두 값이다. 그 밖에는 본문 문장이 표의 내용을 풀어 쓰지 않는다. 표의 수치를 셋 이상 본문에 늘어놓으면 표를 소리 내어 읽는 것이다.
- 실패는 실패한 단계, 확인된 원인, 결과 처리만 적는다. 비슷한 사례는 한 행으로 묶어 표를 짧게 유지한다.

## 사용 모델 및 실행 조건

### 보고서 작성 모델

보고서 본문은 **Solar Pro 4 (`solar-pro4`)** 또는 **Solar Mini 4.5 (`solar-mini-4-5`)**가 직접 작성한다. 실제 세션의 모델 하나를 본문에 정확히 표기하고, 두 모델을 동시에 적지 않는다. 렌더러는 본문에 표기된 모델을 DOCX 작성자 메타데이터에 그대로 옮기므로, 표기가 없거나 둘 이상이면 변환이 중단된다.

- 스크립트, 다른 AI 모델 또는 사람이 본문 문장을 대신 작성하거나 고쳐 위 모델의 작성물로 표시하지 않는다.
- 문체나 구성에 문제가 있으면 보고서 문장을 사람이 직접 고치지 말고, 이 Skill의 지침을 다듬은 뒤 다시 작성하게 한다.
- 모델 식별자나 실행 정보는 사용 환경에서 제공하는 값만 기록한다. 확인할 수 없는 variant, reasoning effort, 토큰 사용량은 추정하지 않는다.

### 예측 모델과 저장소

합성 경로·조건·수율 예측에 쓰는 모델과 그 공식 저장소는 다음과 같다. 보고서의 “사용한 모델” 절에는 실제로 실행한 모델만 적고, 실행하지 않은 모델은 `미실행`으로 구분한다.

| 예측 항목 | 모델 | 저장소 |
|---|---|---|
| 합성 경로 | AiZynthFinder | https://github.com/MolecularAI/aizynthfinder |
| 합성 경로 | SyntheX | https://github.com/schwallergroup/synthex/tree/submission |
| 합성 조건 | ASKCOS Context Recommender | https://gitlab.com/mlpds_mit/askcosv2/context_recommender |
| 합성 조건 | Parrot | https://github.com/wangxr0526/Parrot |
| 산출율 | rxn_yields | https://github.com/rxn4chemistry/rxn_yields |
| 산출율 | DRFP | https://github.com/reymond-group/drfp |

각 모델의 버전·커밋, checkpoint, 설치·실행 절차와 실패 기록은 저장소의 `models/aizynthfinder.md`, `models/synthex.md`, `models/askcos_context_recommender.md`, `models/parrot.md`, `models/rxn_yields.md`, `models/drfp.md`에 있다. 이 Skill 파일만 받아 저장소가 없는 환경이면 위 저장소 주소를 근거로 쓰고, 실행하지 못한 모델의 결과를 지어내지 않는다.

## 문체와 편집
- 한국어로 자연스럽고 간결하게 작성한다.
- 핵심 결과와 판단만 남기고 반복 설명, 장황한 배경 설명, 의미 없는 서론은 줄인다.
- 방법 선택의 이유는 타당성을 이해하는 데 필요한 만큼만 적고, 같은 근거를 반복하지 않는다.
- 단계별 조건·수율은 표로 정리하고, 구조 그림에는 경로 단계 번호를 표시한다.
- 예측값, 문헌값, 계산값, 실험값을 분명히 구분한다. 예측값을 실험 결과처럼 서술하지 않는다.
- 수율이 단계별 값이면 각 단계에 연결한다. 전체 수율을 계산할 경우 가정과 산식을 밝힌다.
- 약어는 처음 나올 때 풀어 쓰고, 단위와 입체화학 표기를 일관되게 사용한다.
- 출처는 해당 주장 가까이에 인용하고, 마지막에 완전한 참고문헌 목록을 둔다.
- **예측 모델의 저장소 주소는 보고서에 넣지 않는다.** 본문·표·참고문헌 어디에도 모델의 GitHub/GitLab 주소를 적지 않는다. 모델은 `사용한 모델과 설정` 표의 이름·버전·커밋·checkpoint로 식별하며, 그것으로 재현에 충분하다. 저장소 주소는 이 Skill 파일이 보관한다.
- 참고문헌에는 문헌·특허·데이터 출처와 계산 도구 문서만 남긴다. 모델 저장소 항목은 넣지 않는다.

## 최종 점검
- 물질명과 구조가 일치하는가?
- 모든 모델 결과에 모델명과 출처/실행 정보가 있는가?
- 보고서 어디에도 예측 모델의 저장소 주소가 들어가지 않았는가?
- 미제공 정보를 추측으로 채우지 않았는가?
- 모델 예측과 문헌·실험 사실을 구분했는가?
- 경로의 각 단계에 조건 및 수율의 제공 여부가 표시됐는가?
- 보고서가 20쪽 이내이고 문장이 압축되어 있는가? 분량을 줄이는 과정에서 요구된 화학적 해석이나 추가 분석 해석을 통째로 빠뜨리지는 않았는가?
- `lint_manuscript.py`를 돌려 지적을 처리했는가? **세 문장 또는 150자를 넘는 문단이 남아 있지 않은가?**
- 본론 각 절에 표·그림·글머리표 중 하나 이상이 있는가? 문단만으로 이어진 절이 없는가?
- 본문 숫자 중 같은 절의 표·그림에 이미 있는 것을 지웠는가?
- 같은 면책이 본문·표 셀·캡션·요약에 중복되지 않는가?
- 보고서 작성 모델(Solar Pro 4 `solar-pro4` 또는 Solar Mini 4.5 `solar-mini-4-5` 중 실제 모델 하나)을 정확히 기재했는가?
- 각 단계의 반응 분류를 이름으로 적고, 그 분류에서 따라오는 화학적 근거를 설명했는가?
- 목표 물질, 경로 도식, 각 중간체·출발물질, 기질 비교 그림이 들어갔는가?
- frontier orbital 준위, 수율 환산 위치, 반응 중심 SASA 그래프를 넣고 실제로 열어 라벨 겹침을 확인했는가?
- 수율 환산값에 평균으로부터의 표준편차 거리를 함께 적고, ±1 표준편차 안이면 그 뜻을 한계로 설명했는가?
- 모델 수율이 문헌과 크게 어긋나는 경우 확인 가능한 원인 가설과 확인 방법을 적었는가?
- 수행한 추가 분석마다 수치·해석·한계 세 가지가 모두 있는가? 표만 남기고 해석을 빠뜨린 절이 없는가?
- 계산 결과를 모델 예측과 문헌에 **각각 따로** 대조했는가? 한쪽과만 같은 방향이면 어느 쪽인지 밝히고 한계 절과 연결했는가?
- 방향 비교에 쓴 수치가 **같은 종류**인가? 단계 수율과 경로 전체 수율을 나란히 놓고 높낮이를 읽지 않았는가?
- 짝이 되는 문헌값이 없는데 방향을 만들어내지 않았는가? 없으면 `비교 불가`라고 썼는가?
- 이탈기·활성화기가 다른 기질을 견줄 때 교과서 반응성 순서와 그 방향을 적었는가?
- 각 절이 표·그림이 아니라 문장으로 시작하는가?
- 추가 분석이 통합 결론의 어느 항목과 연결되는지(또는 연결점이 없는지) 밝혔는가?
- 물질 선정 이유로 든 근거를 실제로 이행했는지, 이행하지 못한 부분을 한계로 짚었는가?
- 경로 채택 기준과 출발물질 재고 근거를 실제 확인 범위에 맞게 썼는가?
- 조건·경로 점수를 수율 또는 성공 확률로 오해하지 않게 설명했는가?
- 각 수율 숫자의 적용 가능 여부와 이유를 표시했는가?
- 통합 검토안에 조건 근거와 미확인 사항이 연결되어 있는가?


## 물질 입력부터 모델 실행까지

This file combines report-writing instructions and the operational workflow. Model weights, datasets, and services must be installed separately.

## 1. 사용자 입력과 작업공간

최소 입력은 물질명과 SMILES다. 가능하면 염/중성형, 입체화학 범위, 출처도 함께 받는다.

사용자가 준 JSON에 `target_name`, `target_smiles`, `target_form`, `stereochemistry`, `source`를 기록한다. 예시 물질을 기본 타깃으로 사용하지 않는다.

입력 구조를 RDKit으로 검증하고 새 물질별 폴더를 만든다. 기존 물질의 결과 폴더를 다른 물질에 재사용하지 않는다.

```powershell
conda run -n aizynth-course python src/prepare_target.py `
  --input <사용자 원본 JSON 경로> `
  --output-dir data/targets/<target-slug>
```

`--input`은 위 스키마의 사용자 원본 JSON이다. `--output-dir`를 생략하면 `target_name`에서 만든 slug로 `data/targets/<slug>/`가 생성된다. 스키마 예시는 현재 타깃의 `data/targets/fluoxetine-multistep-validation/input.json`을 본다. 준비 단계 출력은 그 폴더의 `input.json`과 `target_structure.png`다. invalid SMILES면 중단하고 구조를 임의로 고치지 않는다.
이어 `data/targets/<target-slug>/manifest.json`을 만들고 모델 버전, 설정, 실행 상태, 환경, 입력·출력, 오류를 기록한다. `data/targets/aspirin-helper-validation/manifest.json`을 형식 예시로 참고한다.

저장소 바깥에서 Skill을 재현하려면 먼저 `https://github.com/20251264/organic-synthesis`를 clone하고 저장소 루트에서 명령을 실행한다. 하네스에 이 저장소의 GitHub 주소를 주어 `skill/SKILL.md`를 읽히는 방법도 쓸 수 있고, 실제로 그렇게도 사용했다. 다만 그 방법은 지침만 전달하므로 아래 스크립트 실행과 모델 자산 준비에는 clone한 작업 폴더가 필요하다. 그 다음 모델별 `models/*.md`에 기록된 환경·checkpoint·외부 자산을 준비한다. 코드만 clone해도 대형 모델 가중치와 stock 데이터가 자동으로 제공되는 것은 아니다.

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

### EPI Suite

EPA가 안내하는 EPI Suite web beta API에서 중성형 canonical SMILES 물성 추정을 실행할 수 있다. 결과에는 입력 SMILES, 조회 날짜, API 주소, 모델별 원본 출력, 오류, 제한 사항을 함께 저장한다.

```powershell
conda run -n aizynth-course python src/run_episuite_analysis.py `
  --smiles "<canonical isomeric SMILES>" `
  --name "<물질명과 염/중성형>" `
  --output-dir data/targets/<target-slug>/episuite
```

MPBPWIN의 녹는점·끓는점·증기압, KOWWIN 및 용해도 모델 값은 추정치로 보고한다. 서로 다른 용해도 모델의 값을 평균내지 않는다. 염/중성형이 바뀌면 다시 실행한다. surfactant/polymer 전용 ECOSAR 모듈 오류는 해당 물성 모델의 실패와 구분한다.

### Discovery Studio에 제공할 3D 구조

고정 seed로 RDKit ETKDGv3 conformer를 만들고 MMFF94s로 최소화한 SDF를 생성한다. DS Visualizer에서 좌표를 열어 반응 중심을 확인할 수 있다. atom SASA는 국소 노출을 보는 구조 스크리닝 지표이며, 전이 상태·반응물 간 접근성·활성화 에너지를 계산하지 않는다. 따라서 `Discovery Studio 반응 시뮬레이션` 결과로 부르지 않는다.

```powershell
conda run -n aizynth-course python src/analyze_3d_accessibility.py `
  --output-dir data/targets/<target-slug>/discovery_studio `
  --conformers 30
```

반응 중심 SMILES atom 인덱스와 지표, conformer 수, seed를 manifest에 기록한다. SMILES와 반응 중심 매핑이 검증되지 않았거나 conformer 생성이 실패한 분자는 지표를 내지 말고 원인을 기록한다.

### 하네스 비교

OpenCode, Pi, Feynman 등 하네스를 비교할 때 같은 Skill 파일, 같은 보고서 작성 모델 ID, 같은 입력 자료와 사용자 요청을 사용한다. 가능하면 시스템 프롬프트, temperature, 토큰 한도, 반복 횟수, 웹·도구 접근도 맞춘다. 하네스가 설정을 허용하지 않거나 기본값이 달라 통제가 안 되면 실제 차이를 기록하고 성능 순위나 하네스의 인과 효과를 주장하지 않는다. 각 출력과 실행 설정을 보존하고, 필수 항목 누락·원본 수치 재현·부적용 결과의 분리·근거 없는 주장·결론 일관성을 동일한 rubric으로 평가한다. Feynman telemetry는 프롬프트/출력 이외 metadata를 전송할 수 있으므로 비교 중에는 끈다.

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

## 보고서 작성 모델의 작업

모델별 원본 결과와 manifest를 준비한 다음 이 문서의 보고서 지침을 적용한다. 보고서 작성 모델이 새 물질의 모델 출력이나 외부 모델 접근 없이 Skill만 받은 경우, 화학 예측을 수행했다고 꾸며내지 않는다. 확보된 자료로 부분 보고서를 작성하고 `미실행/미제공` 항목과 필요한 자료를 명시한다. 모델별 출력이 없으면 해당 물질의 합성 경로·조건·수율을 임의로 생성하지 않는다.

최종 문서에는 실제 보고서 작성 모델을 `Solar Pro 4 (solar-pro4)` 또는 `Solar Mini 4.5 (solar-mini-4-5)` 중 해당하는 하나로 표기한다. 사용자가 Skill을 불러 보고서 작성 또는 갱신을 요청하면, 절차만 설명하지 말고 자료 확인부터 DOCX 저장과 검증까지 수행한다.

보고서 최종 원고는 보고서 작성 모델이 이 Skill과 검증된 자료를 읽고 직접 작성한다. 별도 스크립트, 다른 AI 모델 또는 사람이 본문 문장을 대신 작성하거나 고쳐 그 모델의 작성물로 표시하지 않는다. 문체나 구성에 문제가 있으면 사람이 보고서 문장을 직접 고치지 말고, 문제 사례를 이 Skill의 지침에 반영한 뒤 보고서 작성 모델이 다시 작성하게 한다. 이미지·표·서식 적용을 위한 자동화는 수치와 문장을 임의 변경하지 않는 범위에서 쓸 수 있지만, 작성 모델 표기는 실제 작성자와 일치해야 한다.

### 호출 시 실행 절차와 파일 저장

이 Skill을 불러 보고서 작성·갱신을 요청받으면 절차만 설명하지 말고 아래를 끝까지 수행한다. 관련 없는 대화에서는 재생성하지 않는다. 사용자가 SKILL.md를 붙여넣기만 하고 갱신을 요청하지 않았으면 실행할지 먼저 묻는다.

호출 예시:

```text
@synthesis-report-update 플루옥세틴 보고서를 최신 원본으로 갱신해 주세요.
@synthesis-report-update data/targets/<target-slug>/input.json 기준으로 보고서를 갱신해 주세요.
```

본문은 반드시 보고서 작성 모델이 쓴다. 스크립트는 점검과 서식만 담당하며 문장을 작성하거나 고치지 않는다. 실행하지 않은 모델 실행이나 실험을 했다고 주장하지 않는다.

**1) 사전 점검 (preflight)**

저장소 루트에서 실행한다.

```powershell
python src/report/preflight.py --target-json data/targets/fluoxetine-multistep-validation/input.json --target-dir data/targets/fluoxetine-multistep-validation --report report/report.docx
```

- `FAIL`이면 중단하고 막힌 원인을 알린다.
- `WARN`은 기록하고, 부분·초안 보고서가 허용될 때만 진행한다.
- 기존 `report/report.docx`는 교체 전에 `data/targets/<target-slug>/report/backups/report_YYYY-MM-DD_HHMM.docx`로 백업한다.

**2) 자료 수집**

위 `## 입력` 절의 자료 목록을 따른다. 플루옥세틴이면 `data/targets/fluoxetine-multistep-validation/`의 manifest·요약·원본 결과와 `episuite/`, `discovery_studio/`, `harness_comparison/`을 함께 읽고, 이어서 문헌 비교 문서와 `data/results/mopac/summary.json`, 해당 `models/*.md`를 읽는다. 새 타깃이면 그 타깃의 manifest와 원본만 읽는다. 모델을 실행하지 않았거나 출력이 없으면 `미실행`/`미제공`과 필요한 자산을 기록하고 빈칸을 채우지 않는다.

**2-1) 그림 생성**

원고를 쓰기 전에 `src/report/render_figures.py`로 그래프를 만들어 둔다. 출력은 기본적으로 `data/targets/<target-slug>/report/figures/`에 들어간다. 원고에서는 저장소 루트 기준 경로로 참조한다. 결과 파일이 없어 만들어지지 않은 그림은 원고에서 그 사유를 적는다.

**3) 원고 작성**

보고서 작성 모델이 `data/targets/<target-slug>/report/report_YYYY-MM-DD.md`를 작성한다. 플루옥세틴은 `data/targets/fluoxetine-multistep-validation/report/report_2026-12-21.md`에서 출발해 갱신하고, 무관한 초안을 새로 만들지 않는다. 이 파일의 필수 항목·구성·문체 규칙을 따르고, 본문에 로컬 경로·명령어·토큰 수를 넣지 않는다. `report/`에는 최종 DOCX 외의 초안·백업·PDF를 만들지 않는다.

**3-1) 읽기 규칙 점검**

원고를 쓴 뒤 렌더링 전에 린터를 돌린다. 이 스크립트는 글을 고치지 않고 어디가 걸리는지만 알려준다.

```powershell
python src/report/lint_manuscript.py --input data/targets/<target-slug>/report/report_YYYY-MM-DD.md
```

- `[문단]` 세 문장 또는 150자를 넘는 문단. 쪼개거나 글머리표로 바꾼다.
- `[구조]` 표·그림·글머리표 없이 문단만으로 이어진 절. 표나 글머리표를 넣는다.
- `[중복수치]` 같은 절 표에 이미 있는 값을 셋 이상 본문에 늘어놓은 곳. 본문에서 지우고 표를 가리킨다.
- `[면책반복]` 앞서 이미 밝힌 면책을 되풀이한 곳. 뒤의 것을 지운다.

지적을 고친 뒤 다시 돌린다. 남겨야 할 지적이 있으면 그 이유를 한 줄로 설명할 수 있어야 한다. 해석을 통째로 지워서 지적을 없애지 않는다. 지적은 글의 길이가 아니라 형태에 대한 것이다.

**4) 렌더링**

```powershell
python src/report/render_report.py --input data/targets/<target-slug>/report/report_YYYY-MM-DD.md --output report/report.docx
```

- 출력 경로는 항상 `report/report.docx`로 고정한다. 날짜가 붙은 파일명이나 다른 이름으로 렌더링하지 않는다.
- 렌더러는 허용된 보고서 작성 모델 표기를 강제하고 Markdown을 DOCX로 변환할 뿐, 내용을 고치지 않는다.
- 렌더링에 성공하면 렌더러가 `report/`를 정리한다. 최신 보고서 외의 파일은 삭제되어 폴더에 보고서 하나만 남는다. 정리를 건너뛰어야 할 때만 `--keep-extras`를 쓰고, 그 사실을 응답에 밝힌다.
- `report/` 안의 디렉터리는 삭제하지 않고 보고만 하므로 직접 지운다.

**5) 검증**

- DOCX가 열리는지, 20쪽 이하인지, 표와 구조 그림이 있는지, 핵심 수치가 원고·manifest와 일치하는지, 작성자 메타데이터가 본문에 표기한 작성 모델과 같은지 확인한다.
- `report/`에 `report.docx` 하나만 있는지 확인한다.
- 검증이 실패하면 백업을 복구하고, `report/report.docx`에 반쪽짜리 보고서를 남기지 않는다.

**6) 실행 기록**

`data/targets/<target-slug>/report/manifest.json`에 스킬 경로·해시, 타깃명·SMILES·형태·입체화학·출처, 입출력 파일, 모델별 상태(`succeeded`/`failed`/`not_run`/`not_provided`), 렌더러 버전, 날짜, 주의사항을 기록한다.

**7) GitHub 반영**

저장소 remote가 `https://github.com/20251264/organic-synthesis.git`이면 DOCX 검증 성공 후 `report/report.docx`와 해당 타깃의 `data/targets/<target-slug>/report/` 원고·매니페스트만 stage해 현재 브랜치에 commit/push한다. 사용자의 다른 변경은 포함하지 않는다. 인증이나 push가 실패하면 검증된 로컬 보고서는 유지하고, 로컬 저장 성공과 push 실패를 나누어 알린다.

**8) 응답**

보고서 경로, 쪽수, 핵심 결과, 한계·미실행 항목을 밝힌다. 실행 환경에 파일 쓰기나 DOCX 생성 기능이 없으면 `report/report.docx`가 갱신됐다고 말하지 않는다. 그 경우 작성한 본문을 제공하고 어떤 파일 접근이 없어 저장하지 못했는지 밝힌다.

이 저장소의 보고서 작성 요청에서 최종 출력은 DOCX 하나다. 이전 DOCX를 형식이나 기존 내용 참고로 열 수 있지만, 수치와 사실은 최신 타깃 원본 결과에서 다시 확인한다.

### 보고서 예시에서 옮긴 구성·표현 규칙

- 첫 페이지에 제목, 대상 물질과 구조, 실제 작성 모델, 작성일을 둔다. 요약은 핵심 결과를 3–5문장 또는 최대 4개 글머리표로 정리한다.
- 결과 순서는 목표 물질·선정 이유, 모델과 선택 이유, 완결된 AI 경로 그림, 단계별 조건·수율 판정, 문헌과의 비교, 모델 성능·한계, 실제 수행한 추가 분석, 결론, 참고문헌으로 구성한다.
- 핵심 경로는 단계 번호와 구조식을 보이는 그림으로 제시한다. 출발물질 근거, 반응 유형과 가능한 조건은 그림 또는 바로 아래 경로 표에 연결한다. 실패한 경로를 성공 경로 그림에 섞지 않는다.
- 각 단계 표는 반응물→생성물/반응 유형, 경로 점수의 뜻과 출발물질 근거, 모델별 조건 후보, 수율 원출력·적용 판정을 연결한다. 상위 조건 후보는 각 모델의 순위를 보존한다.
- 모델 선택 이유는 해당 모델이 어떤 질문에 답하는지 한 문장으로 설명한다. 실행 환경·버전·checkpoint·설정은 재현에 필요한 범위만 적고, 장황한 로그·명령·토큰 정보는 본문에서 생략한다.
- 문헌 경로·수율과 AI 경로·예측은 출발물질, 염/자유 염기, 조건이 같은지 확인한 뒤 비교한다. 다른 조건에서 얻은 특허 수율을 AI 예측의 검증값으로 둔갑시키지 않는다.
- 결론에는 우선 검토 경로와 조건, 그 근거, 적용 가능한 수율의 유무, 가장 중요한 후속 확인 사항을 연결한다. 한계를 반복하는 대신 한 곳의 간결한 표/문단에서 정리한다.

### 수율 보정과 MOPAC 해석 근거

- RXN Yields의 표준화 점수는 백분율 수율이 아니다. 정확한 checkpoint 훈련 분할에서 평균·표준편차를 추출할 수 있을 때만 그 scaler로 변환한다. 현재 저장소의 정확한 훈련 분할 scaler가 없으면 원점수를 우선 보존한다.
- 공개 전체 milligram 통계로 환산한 경우는 근사 AI 예측으로 표시한다. 현재 fluoxetine 원점수 `0.4874815643`, `−0.7263706326`의 과거 환산치 69.83%, 37.49%도 정확한 훈련 분할 scaler를 쓴 실험 수율이 아니다. 체크포인트의 평가 R² 약 0.1945는 제한적인 성능 근거일 뿐 특정 반응의 예측 정확도를 보증하지 않는다.
- 환산값과 함께 **표준화 점수가 환산에 쓴 통계의 평균에서 몇 표준편차 떨어져 있는지**를 적는다. 표준화 점수가 곧 그 거리이므로 `+0.49σ`, `−0.73σ`처럼 바로 쓸 수 있다. 출력이 ±1 표준편차 안에 있으면 그 사실을 명시하고, 낮은 평가 R²와 함께 두었을 때 **그 예측이 데이터셋 평균을 내놓은 것과 뚜렷이 구별되지 않는다**는 점을 한계로 적는다. 이것은 모델을 깎아내리는 서술이 아니라 환산값을 읽는 법이므로 생략하지 않는다.
- 모델 출력이 같은 반응의 문헌 실험 수율과 크게 어긋나면, 어긋남만 적고 끝내지 말고 **확인 가능한 원인 가설을 하나 이상 제시**한다. 가설은 그 체크포인트의 학습 데이터 범위, 반응 분류의 학습 분포 내 희소성, 반응 규모·용매·염 형태의 차이처럼 뒤에 확인할 수 있는 것으로 쓰고, 가설임을 밝히며 확인 방법을 함께 적는다.
- DRFP는 fingerprint 표현만 제공하며 회귀기를 별도로 학습해야 한다. 현재 Buchwald–Hartwig용 checkpoint는 fluoxetine O-arylation 예측에 적용하지 않는다. 같은 반응 도메인과 데이터 분할에서 학습·독립 평가된 회귀기가 없으면 적용 가능한 DRFP 수율을 제시하지 않는다.
- MOPAC 보조 분석의 재현 조건은 MOPAC 23.2.5, RDKit 2023.09.6, PM7/PRECISE, 중성 분자·진공, ETKDGv3 seed `20261217`, 가능한 구조의 MMFF94 사전 최소화다. 원본 `.mop`/`.out`과 파싱 결과를 대조하고 수렴 여부를 확인한다.
- 현재 7개 구조의 fluoxetine MOPAC 결과는 표적물 (생성열 −160.209 kcal/mol, 쌍극자 5.204 D, HOMO −9.228 eV, LUMO −0.363 eV), amino alcohol (−30.407, 2.424, −8.980, 0.153), amino ketone (−14.988, 3.815, −9.305, −0.551), p-Cl 아릴 기질 (−146.166, 1.438, −10.453, −1.113), p-F 아릴 기질 (−184.418, 1.763, −10.696, −0.979), N,N-dimethyl amino alcohol (−31.974, 2.754, −8.603, 0.063), N,N-dimethyl fluoxetine ether (−162.083, 4.265, −8.995, −0.436) 순이다. 타깃별 원본 JSON을 확인하고 실제 일치할 때만 수치를 사용한다.
- MOPAC 값은 단일 기체상 conformer 계산이다. 원소 조성이 다른 분자 간 생성열을 안정도 순위로 비교하지 않고, HOMO/LUMO·쌍극자를 반응 장벽, 속도, 수율, 물질의 고체/기체 상태 또는 용해도의 **증거로 단정하지 않는다**.
- 단정하지 않는 것과 해석하지 않는 것은 다르다. 계산을 했으면 **그 결과가 이 경로에 대해 무엇을 시사하는지 정성적으로 해석한다.** 특히 같은 반응의 서로 다른 기질(예: 주 경로와 대안 경로의 이탈기가 다른 아릴 기질)을 모두 계산했다면, frontier orbital 에너지와 쌍극자를 나란히 비교하고 두 기질의 친전자성 차이가 어느 방향인지 적는다.
- **그 방향을 모델 예측과 문헌 각각에 따로 대조한다.** 계산이 둘 중 한쪽과만 같은 방향이면 어느 쪽과 같고 어느 쪽과 다른지 명시한다. `둘 모두와 일관되지 않는다`처럼 뭉뚱그리면 그 비대칭이 사라진다.
- **방향 비교는 같은 종류의 값끼리만 한다.** 단계 수율은 단계 수율과, 경로 전체 수율은 전체 수율과 견준다. 전체 수율은 단계 수율의 곱이라 당연히 낮으므로, 전체 수율을 다른 기질의 단계 수율 옆에 놓고 높낮이를 읽으면 없는 차이를 만들어낸다. 염 형태·용매·온도·스케일이 다른 값도 같은 줄에 놓지 않는다.
- **짝이 되는 값이 없으면 방향을 만들지 않는다.** 한 기질에만 문헌 단계 수율이 있고 다른 기질에는 없으면 `문헌에는 대응하는 단계 수율이 없어 방향을 비교할 수 없다`고 쓴다. 모델 예측과만 비교할 수 있으면 그 한쪽만 적는다. 비교 가능한 짝을 못 찾았다는 사실 자체가 결과이며, 비슷해 보이는 다른 수치로 빈자리를 메우지 않는다.
- 방향 비교에 쓴 숫자는 **각각 단계 수율인지 경로 전체 수율인지, 어떤 염 형태·조건에서 나온 값인지** 그 문장에서 밝힌다. 밝힐 수 없는 숫자는 비교에 쓰지 않는다.
- 위 조건을 모두 만족하는 비교에서 계산이 문헌과 같은 방향이고 모델 예측과 반대 방향이면, 그것은 **예측 모델의 한계를 받치는 독립적인 근거**다. 그렇게 적고 `모델의 성능과 한계` 절에서 해당 모델 행과 연결한다. 반대로 계산이 모델 쪽과 같으면 그렇게 적는다. 어느 경우든 단일 기술자 하나로 수율 순위를 정하지는 않는다.
- 해석에는 한 문장짜리 한계를 붙이되, 계산 조건 자체(기체상 단일 conformer, 용매·염 형태·전이상태 없음)는 절 머리의 조건 서술에서 한 번만 적고 해석마다 되풀이하지 않는다. 해석을 생략해 표만 남기지 않는다.

### 라세미체 플루옥세틴 사례의 추가 분석 재현 규칙

아래 규칙은 입력 구조가 이 사례의 canonical isomeric SMILES `CNCCC(Oc1ccc(C(F)(F)F)cc1)c1ccccc1`와 일치할 때만 적용한다. 해당 타깃의 저장소 파일이 제공되면 다음 자료를 먼저 읽고 원본 수치와 대조한다.

- `data/targets/fluoxetine-multistep-validation/manifest.json`
- `data/targets/fluoxetine-multistep-validation/analysis_summary.md`
- `data/targets/fluoxetine-multistep-validation/input.json`, `aizynthfinder/routes.json`, `route/route_steps.json`, `route/reaction_smiles.txt`, `askcos_context/step1.json`, `askcos_context/step2.json`, `parrot/predictions.csv`, `rxn_yields/predictions.json`
- `data/targets/fluoxetine-multistep-validation/episuite/episuite_summary.json` 및 `episuite_web_result.json`
- `data/targets/fluoxetine-multistep-validation/discovery_studio/accessibility_metrics.csv` 및 `accessibility_metrics.json`
- `data/targets/fluoxetine-multistep-validation/harness_comparison/comparison.md`, `opencode.md`, `pi.md`, `feynman.md`
- `src/run_episuite_analysis.py`, `src/analyze_3d_accessibility.py`
- `data/results/mopac/summary.json` (분자명/SMILES가 보고 대상과 일치할 때만 사용)
- `data/results/literature/model_comparison.md`, `fluoxetine_route_comparison.md`, `data/results/aizynthfinder/candidate_screening.md` (문헌·모델 비교에만 사용)

보고서에는 실제 완료된 분석만 다음 원칙으로 요약한다.

0. **경로·조건·수율 결과 판정:** AiZynthFinder는 108개 탐색 경로 중 37개 solved를 반환했고 선택 route index 0은 2단계, configured ZINC 기준 말단 전구체 2/2 stock 판정이다. 두 template label `Unrecognized`는 route 탐색 실패가 아니라 분류 taxonomy 한계다. 1단계 NaBH₄/MeOH는 Parrot 상위 제안에만 있으며 ASKCOS 상위 1개에는 환원제가 없다. 2단계 NaH/DMSO만 Parrot과 ASKCOS 상위 후보에서 일치하고, ASKCOS 제안 온도 337.98 K는 64.83 °C다. RXN Yields 원출력 0.4874815643, −0.7263706326은 표준화 점수이며 실험 백분율 수율이 아니다. 정확한 훈련 분할 scaler가 없어 공개 집계 통계로 환산한 수치를 쓰더라도 근사 AI 예측으로만 표시한다. SynthEx의 세 실행은 유효 route를 만들지 못했고, 저장된 DRFP 수율 회귀기는 Buchwald–Hartwig 영역이므로 플루옥세틴 경로에 적용하지 않는다. N,N-dimethyl 대안 경로에서 demethylation 시약·부산물이 반응식에 빠졌다면 단계 조건·수율 결론에서 제외한다.
1. **EPI Suite:** 중성 free-base canonical SMILES 입력 결과를 추정값으로 표시한다. MP 105.2667 °C, BP 347.2288 °C, 25 °C 증기압 0.003356 Pa, logKow 4.6483, WSKOWWIN 용해도 11.8257 mg/L, WATERNT 용해도 0.9577 mg/L, Henry 상수 8.90×10⁻⁸ atm·m³/mol, logKoc 4.97065를 원본 요약과 대조한다. 용해도 모델 결과를 평균내거나 하나만 확정값으로 선택하지 않는다. surfactant/polymer ECOSAR 8개 모듈의 입력 범주 오류는 EPI Suite 전체 실패로 처리하지 않는다.
   물성값을 나열만 하지 말고 **반응 조건과 대조한 상태 해석을 반드시 쓴다.** 추정 녹는점·끓는점을 해당 단계의 제안 반응 온도와 직접 비교해, 그 온도에서 물질이 고체로 석출될 여지가 있는지, 끓는점까지 여유가 충분해 기화가 문제되지 않는지를 정성적으로 판단한다. 반응 용매의 녹는점·끓는점 범위도 함께 언급해 반응 온도가 용매의 액체 구간 안에 있는지 적는다. 증기압과 logKow는 취급·후처리 해석에 필요한 만큼만 쓴다.
   한계는 이 해석에 고유한 것만 한 문장으로 쓴다. 예로 용해도 두 모델의 차이가 크면 단일 값으로 단정하지 않는다는 점, 염/중성형이 바뀌면 다시 추정해야 한다는 점이다. 추정값이라는 일반 면책은 첫 등장에서 이미 밝혔으므로 반복하지 않는다. 용해·석출 여부를 확정하지는 말되 해석 자체를 생략하지 않는다.
2. **3D/SASA와 Discovery Studio:** RDKit ETKDGv3, 분자별 conformer 30개, MMFF94s 최소화, 30개 전체 평균 FreeSASA라는 계산 조건을 명시한다. 평균 반응 중심 SASA는 amino-ketone carbonyl C 4.433 Å², amino-alcohol O 23.674 Å², aryl-fluoride ipso C 3.079 Å², aryl F 64.943 Å²다. Discovery Studio Visualizer에서 확인한 범위는 네 분자의 전체 120-conformer SDF를 화면에 표시한 구조 확인이다. 별도로 만든 최저 에너지 conformer 4개 SDF는 DS에서 확인하지 않았다. SASA를 반응물 간 접근 거리, 전이상태, 활성화 에너지, 반응속도, DS의 계산 결과로 표현하지 않는다.
   이 분석의 목적은 **반응물 접근성**이므로 수치를 표로만 두지 말고 해석한다. 각 반응 중심이 친핵체 쪽인지 친전자체 쪽인지 밝히고, 노출된 중심과 가려진 중심을 구분해 어느 쪽이 입체적으로 접근하기 쉬운지 적는다. 가려진 중심이 있으면 무엇이 가리고 있는지(인접 치환기, 고리 수소 등)를 구조에 근거해 설명한다.
   한계는 한 문장으로 쓴다. 접근성이 좋다는 것이 반응이 잘 된다는 뜻은 아니며, 반응물이 만나는 거리·전이상태·속도는 계산하지 않았다는 점이다. 이 문장은 절에 한 번만 두고 중심마다 반복하지 않는다.
3. **하네스 비교:** `harness_comparison/comparison.md`의 입력 동일성, 버전·도구 조건과 세 출력에 근거한다. 비교의 결과로 먼저 쓸 것은 rubric 점수가 아니라 **실제로 관찰된 하네스 간 차이**다. 실행을 완주시키기 위해 하네스마다 무엇을 다르게 해야 했는지(단계 수 제한, 도구 비활성화 옵션의 지원 여부, 작업 폴더 격리 등)를 본문 결과로 올리고, 그 차이가 산출물에 영향을 줄 수 있는 지점을 적는다. 세 출력이 핵심 과학 사실에서 일치했다면 그 사실도 함께 쓴다.
   정성 rubric 점수는 보조로만 쓴다. 모든 하네스가 만점을 받아 점수가 서로를 구분하지 못하면, 그 사실 자체를 **rubric이 포화되어 변별력이 없다**고 적고 점수를 비교 결과로 내세우지 않는다. 어느 경우에도 통계적 동등성, 하네스의 인과 효과, 성능 순위로 확대 해석하지 않으며, 기본 프롬프트·설정·도구 동작 차이를 제한점으로 명시한다.
4. 이 사례의 기존 DOCX는 형식 참고 자료일 뿐 재현 근거가 아니다. 최신 manifest와 원본 JSON/CSV/분석 Markdown의 숫자 및 상태가 다르면 원본 결과를 따른다. 존재하지 않는 자료는 읽었다고 주장하지 않고 미제공으로 표시한다.
5. MOPAC은 `data/results/mopac/summary.json`의 분자명·SMILES가 보고 대상과 일치하는지 확인하고, manifest와 별도 파일에서 얻은 결과라면 출처 경로를 함께 남긴다. SynthEx 실행 실패와 DRFP의 체크포인트/도메인 부적합은 각 모델 문서와 원본 로그에 근거해 분리하며, 실행하거나 결과 파일을 확인하지 않은 상태를 성공 결과로 바꾸지 않는다.

이 추가 분석은 “추가 분석” 절에 넣고, 요약에는 핵심 메시지를 한 개의 짧은 글머리표로만 압축한다. 본문은 표와 설명을 합쳐 중복을 줄인다. 전체 분량은 20쪽 이하로 유지한다.

추가 분석의 각 절은 **수치 표와 그 수치의 해석을 함께** 담는다. 표만 싣고 해석 없이 한계 문장으로 끝내지 않는다. 각 절은 다음 세 가지를 순서대로 쓴다.

1. 계산·조회 조건과 결과 수치.
2. 그 결과가 이 경로·조건·물질에 대해 시사하는 바의 정성적 해석. 비교할 짝이 있으면 비교한다.
3. 그 해석에 고유한 한계 한두 문장. 일반 면책은 첫 등장에서 이미 밝혔으므로 되풀이하지 않는다.

그리고 추가 분석이 주 경로나 조건 판단과 맞닿는 지점이 있으면 통합 결론 절에서 한 문장으로 연결한다. 추가 분석은 경로 우선순위를 뒤집는 근거가 되지 못하지만, 그렇다고 결론과 무관한 부록도 아니다. 어떤 추가 분석이 결론의 어느 항목을 보강하거나 어느 확인 항목을 새로 만들었는지 밝히고, 실제로 연결점이 없으면 없다고 쓴다.

## 보고서 산출 위치

최종 보고서는 `report/report.docx`로 저장한다. `report/`에는 이 파일 하나만 둔다. 렌더러가 렌더링 성공 후 그 외의 파일을 삭제해 이 규칙을 강제한다.

이 Skill은 `skill/SKILL.md` 한 파일이 전부다. `skill/`에는 다른 파일을 두지 않는다. 스크립트와 타깃별 산출물은 저장소의 기존 규칙을 따라 각각 `src/`와 `data/targets/<target-slug>/` 아래에 둔다.

```text
skill/SKILL.md                              # 이 파일 - 스킬 전체
src/report/
├── preflight.py                             # 읽기 전용 사전 점검
├── render_report.py                         # 백업 → 렌더 → 검증 → report/ 정리
└── md_to_docx.py                            # Markdown → DOCX 변환
data/targets/<target-slug>/report/
├── report_YYYY-MM-DD.md                     # 편집 가능한 원고
├── manifest.json                            # 실행 기록
└── backups/                                 # 교체 전 보고서 백업
report/report.docx                          # 최종 보고서 (이 파일 하나만)
```

원고의 그림 경로는 저장소 루트 기준으로 쓴다. 렌더러를 저장소 루트에서 실행해야 그림이 찾아진다.

OpenCode는 `.opencode/skills/`, `.claude/skills/`, `.agents/skills/`에서만 스킬을 찾으므로, `.opencode/skills/synthesis-report-update/SKILL.md`에 이 파일을 읽으라는 짧은 포인터만 둔다. 내용은 그 포인터에 중복해 적지 않는다.

## 안전 규칙

- 백업과 렌더링·검증 성공 없이 `report/report.docx`를 덮어쓰지 않는다.
- 다른 타깃의 결과를 이 타깃의 근거로 재사용하지 않는다.
- 모델 출력, 문헌 값, 실험 결과를 지어내지 않는다.
- Skill과 자료가 어긋나면 임의로 고치지 말고 중단한 뒤 불일치를 알린다.
