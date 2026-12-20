---
name: synthesis-report-update
description: AI 신약 유기합성 보고서를 작성·갱신한다. 호출되면 설명만 하지 말고 자료 점검부터 Solar Mini 4.5의 원고 작성, report/report.docx 렌더링·검증까지 수행한다.
---

# Synthesis Report Update

이 파일은 OpenCode가 스킬을 찾을 수 있게 두는 진입점이다. OpenCode는 `.opencode/skills/`, `.claude/skills/`, `.agents/skills/`에서만 스킬을 찾고 저장소 루트의 `skill/`은 찾지 않기 때문이다.

**스킬 본문은 `skill/SKILL.md`에 있다. 그 파일을 읽고 그대로 따른다.**

`skill/SKILL.md`에 보고서 내용 규칙(필수 항목, 구성, 문체, 수율 보정·MOPAC 해석 근거)과 실행 절차(사전 점검 → 자료 수집 → Solar Mini 4.5 원고 작성 → 렌더링 → 검증 → 기록 → GitHub 반영)가 모두 들어 있다. 스크립트는 `src/report/`에, 원고·실행 기록·백업은 `data/targets/<target-slug>/report/`에 있다. `skill/`에는 `SKILL.md` 하나만 둔다.

규칙을 고칠 때는 `skill/SKILL.md`만 고친다. 이 파일에 내용을 중복해 적지 않는다.
