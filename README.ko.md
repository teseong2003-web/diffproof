# DiffProof

AI가 변경한 코드를 실제로 검증하도록 돕는 Agent Skill입니다. Git 작업 트리와 스테이징 영역의 변경 파일을 조사하고, 파일명에 따른 위험 분류 및 확인 항목을 제안합니다. 실제 테스트의 성공 여부는 에이전트가 실행 결과로 증명해야 합니다.

Git과 Python 3.9 이상이 필요합니다. Node.js가 있다면 `npx skills add teseong2003-web/diffproof --skill diffproof` 설치 명령을 사용할 수 있습니다(실제 CLI 설치 테스트는 아직 미완료). 또는 `skills/diffproof` 폴더 전체를 대상 프로젝트의 `.agents/skills/`(Codex) 또는 `.claude/skills/`(Claude Code)에 복사한 후 새 세션에서 DiffProof 스킬을 사용해 변경사항을 검증하라고 요청하세요. 실제 에이전트 연동 테스트는 아직 진행하지 않았습니다.

```sh
python3 skills/diffproof/scripts/scan.py --repo /path/to/project
python3 -m unittest discover -s tests -v
```

## 테스트한 코드와 커밋할 코드가 다를 때

커밋할 변경을 먼저 등록하고 작업 중인 파일에서 그 변경을 되돌리면, `git diff HEAD`에 아무것도 안 나와도 실제 커밋할 내용은 다를 수 있어요. DiffProof는 두 곳에 변경이 있다고 표시합니다(`MM`). 작업 중인 파일로만 테스트를 통과했다면, 그 결과는 작업 중인 버전에만 적고 검사하지 않은 커밋 예정 버전은 `NOT RUN`으로 표시합니다.

스캐너는 파일 본문을 읽거나 외부 서버에 전송하지 않습니다. 이미 커밋된 브랜치 간 차이는 별도 Git diff 검토가 필요합니다. 위험 태그는 보안 취약점 판정이 아닙니다. 자세한 설명은 [영문 README](README.md)를 참고하세요.
