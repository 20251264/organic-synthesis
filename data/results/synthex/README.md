# SynthEx fluoxetine runs

SynthEx/Solar Pro 4를 세 번 실행했다. 한 번은 파이프라인을 완료했지만 Critic이 유일한 경로를 불완전하다고 판정했다. 두 번은 Route Builder의 graph-edit 검증에서 실패했다. 세부 내용은 각 `*-report.md`, `*-execution.json`, `*-manifest.json`, `*-console.log`와 [모델 기록](../../../models/synthex.md)을 참조한다.

첫 실행의 `status=complete`는 계산 파이프라인 완료 상태다. 그것을 화학 경로의 성공으로 보고하지 않는다. 모든 실행은 AiZynthFinder leaf completion을 끈 Solar 전용 프로파일을 사용했다.
