# commit-format-guard

Claude Code가 `git commit`을 실행하기 직전에 커밋 제목이 `type: 제목` 형식인지 검사하는 플러그인입니다. 형식이 맞지 않으면 커밋을 차단하고 이유를 알려줍니다.

## 설치

`python` 명령이 실행되는 환경이 필요합니다.

```
claude plugin marketplace add kgy2610/commit-message-guard
claude plugin install commit-format-guard@commit-format-guard-marketplace
```

열려 있는 세션에는 `/reload-plugins`를 실행하거나 새로 시작해야 적용됩니다.

## 커밋 제목 규칙

`type: 제목` 형식이며, 콜론 뒤에 공백 한 칸이 있어야 합니다.

사용할 수 있는 type: `feat`, `fix`, `refactor`, `docs`, `style`, `test`, `chore`, `perf`, `build`, `ci`

| 커밋 제목 | 결과 |
|---|---|
| `feat: 로그인 기능 추가` | 통과 |
| `로그인 기능 추가` | 차단 |
| `feat:로그인 기능 추가` | 차단 (공백 없음) |
| `feat(auth): 로그인 기능 추가` | 차단 (scope 미지원) |

## 동작 방식

`PreToolUse` 훅이 `Bash`와 `PowerShell` 도구의 명령을 확인합니다. `git commit`이면 제목(첫 줄)을 추출해 검사하고, 형식이 틀리면 종료 코드 2로 실행을 막습니다.

## 한계

- Claude Code가 실행하는 커밋만 검사합니다. 터미널에서 직접 하는 커밋은 검사하지 않습니다.
- 명령에서 제목을 알 수 없으면 통과시킵니다. 예: 편집기로 작성, `-F 파일`, 변수나 명령 치환으로 만든 메시지.

## 제거

```
claude plugin uninstall commit-format-guard@commit-format-guard-marketplace
```

## 구조

```
.claude-plugin/marketplace.json      마켓플레이스 정의
commit-format-guard/
  .claude-plugin/plugin.json         플러그인 정보
  hooks/hooks.json                   훅 등록
  hooks/commit_format_guard.py       검사 스크립트
```
