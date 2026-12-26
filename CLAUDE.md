@AGENTS.md

이어서 할 일과 주의할 점은 [docs/handover-claude-code.md](docs/handover-claude-code.md)에 있다. 작업을 시작하기 전에 읽는다.

## 저장소 정리 규칙

- 파일 삭제, 큰 구조 변경, 외부 모듈 제거는 목록(Before, After)을 먼저 보여 주고 승인받는다.
- `git push -f`, `git reset --hard`처럼 기록을 없애는 명령을 쓰지 않는다. 파일은 `git mv`로 옮긴다.
- 병합되지 않은 브랜치는 `archive/<브랜치명>` 태그를 만들고 SHA를 확인한 뒤 지운다.
- 파일을 옮기면 상대 경로, 빌드 스크립트, 문서 링크를 함께 고친다.
- `.env`, API 키, 토큰, 인증서, 조종기 보정 파일을 커밋하지 않는다.
- 새 문서는 최상위가 아니라 `docs/`에 둔다. `README.md`를 바꾸면 `README.en.md`도 함께 바꾼다.
