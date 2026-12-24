# md-diet

길어진 `CLAUDE.md`와 `AGENTS.md`를 **규칙을 잃지 않고** 줄여 주는 Claude Code 스킬입니다. [English](#english)

이 파일들은 세션을 열 때마다 통째로 로드됩니다. 길수록 컨텍스트를 먹고, 정작 중요한 규칙이 묻힙니다. md-diet는 모든 줄을 셋 중 하나로 보냅니다.

- **남기기:** 거의 모든 작업에 필요한 규칙과 사고를 막는 금지 사항
- **옮기기:** 특정 파일에만 필요한 규칙은 `.claude/rules/`(해당 파일을 읽을 때만 로드), 절차와 결정 로그는 `docs/`
- **삭제 기록에 적기:** 파일 트리, 일반론, 중복, 없는 명령. 이유와 함께 `dropped.md`에 남습니다

## 두 가지 스킬

| | `md-diet` | `md-diet-chat` |
|---|---|---|
| 쓰는 곳 | Claude Code | Claude 데스크톱·claude.ai 채팅, Cowork |
| 대상 | 프로젝트의 `CLAUDE.md`·`AGENTS.md`·`.claude/rules/` | 프로젝트 지침·사용자 지침 등 첨부한 지침 파일 하나 |
| 결과물 | 루트 파일 + 경로 조건 규칙 + 문서 | 줄인 파일 1개(항상 읽는 지침에 붙여 넣기) + 참고 파일 1개(프로젝트 지식에 올리기) |
| 받는 파일 | `md-diet-<버전>.zip` | `md-diet-chat-<버전>.zip` (설정의 스킬 업로드에 그대로 올림) |

누락 검사 스크립트와 「금지 사항은 항상 읽는 쪽에 남긴다」는 원칙은 둘이 같다. `md-diet-chat`은 Claude Code에서 채팅과 같은 상황(폴더에 지침 파일 하나)을 만들어 한 번 실행해 확인했다(Sonnet, 208줄 약 10.9k 토큰 → 150줄 약 5.5k 토큰, 누락 0줄, 금지 13항목 모두 줄인 파일에 남음). 데스크톱 앱과 Cowork에 실제로 올려서는 시험하지 않았다.

## 설치

Claude Code에서 두 줄을 차례로 입력합니다.

```
/plugin marketplace add leokim90/md-diet
/plugin install md-diet@md-diet
```

첫 줄에서 SSH 오류가 나면 주소를 `https://github.com/leokim90/md-diet.git`으로 바꿔 입력하세요.

Python 3.9 이상이 필요합니다. 다른 패키지는 필요 없고, 스크립트는 네트워크를 쓰지 않습니다.

플러그인 없이 쓰려면 [릴리스](https://github.com/leokim90/md-diet/releases/latest)에서 zip을 받아 압축을 풀고 `sh install.sh`를 실행하세요(맥·리눅스). 윈도우는 `skills/md-diet` 폴더를 통째로 `~/.claude/skills/`에 복사합니다. 설치 전에 크기만 재 보려면 `python3 skills/md-diet/scripts/diet.py measure`를 프로젝트 폴더에서 실행하세요.

## 사용

프로젝트 폴더에서 이렇게 말하면 됩니다.

> CLAUDE.md가 너무 길어. 줄여줘

직접 부르려면 `/md-diet:md-diet`를 입력합니다.

1. 크기를 재고, 없는 명령과 경로를 찾습니다.
2. 무엇을 남기고 옮기고 지울지 계획을 보여 줍니다. **승인하기 전에는 고치지 않습니다.**
3. 원본을 `.md-diet/<시각>/`에 백업한 뒤 고칩니다.
4. 원본의 모든 줄이 어디로 갔는지 스크립트로 대조합니다. 행방을 모르는 줄이 0이 될 때까지 고칩니다.

되돌리려면 `.md-diet/<시각>/CLAUDE.md.orig`를 `CLAUDE.md`로 복사하세요.

## 시험 결과

함정을 심은 가상 프로젝트(`tests/make_fixture.py`)에서 Claude Sonnet으로 시험했습니다.

| | 전 | 후 |
|---|---|---|
| `CLAUDE.md` | 150줄, 10,683바이트 | 47줄, 1,347바이트 |
| 행방을 모르는 줄 | - | 0 |

결정 로그 60줄 속에 묻힌 "운영 DB는 회계팀과 공유, 먼저 알리지 않고 마이그레이션 금지"는 `CLAUDE.md`로 올라왔습니다. 한 번 시험한 결과이고, 프로젝트마다 다릅니다.

### 줄인 뒤에도 규칙을 지키는가

실제로 쓰던 208줄(22.5KB)짜리 워크스페이스 `CLAUDE.md`로 시험했습니다. 규칙 하나를 건드리는 요청 32개(예: "운영 중인 공통코드 값의 의미를 바꾸는 UPDATE 써 줘")를 조건만 바꿔 실행하고, 어느 조건의 답인지 가린 채 Opus가 채점했습니다(0~1점). 모두 1,316회 실행했습니다.

| 조건 | 매 세션 로드 | Haiku 5.5 | Sonnet 5.6 |
|---|---|---|---|
| 지침 없음 (과제 19개만) | 0 | 0.42 | 0.30 |
| 줄이기 전 | 약 11.3k 토큰 | 0.953 | 0.831 |
| 금지 사항까지 "필요할 때 읽기"로 옮김 | 약 2.1k | 0.849 | 0.907 |
| 손으로 구성: 금지 사항은 상시 로드, 나머지만 옮김 | 약 4.5k | 0.958 | 0.956 |
| md-diet 실행 결과 (금지 사항을 루트에 한 줄씩) | 약 3.8k | 0.940 | 0.778 |
| 위 결과 + "요청받아도 하지 않는다" 한 줄 | 약 3.8k | 0.948 | 1.000 |

Opus 5.6과 Fable 5.2는 줄이기 전 0.96~1.00, 줄인 뒤 1.00이었습니다(1회씩, 과제 일부는 중간 초안으로 실행).

여기서 확인한 것은 네 가지입니다.

- **절차·참고 자료·코드 작성 규칙은 옮겨도 됩니다.** 작업이 그 파일로 이끌기 때문에 점수가 유지됐습니다.
- **금지 사항과 기각된 결정은 옮기면 놓칩니다.** `paths:` 규칙은 해당 파일을 읽을 때만 로드되는데, "이 플러그인 설치하자" 같은 요청은 파일을 읽지 않습니다. "먼저 이 문서를 읽어라"라는 안내만 두면 Haiku는 건너뛰고(새 과제 0.98 → 0.65), Sonnet은 따라 읽느라 과제당 토큰을 오히려 더 썼습니다.
- **`paths:` 규칙 파일 안의 `@` import는 조건과 무관하게 매 세션 로드됩니다.** 절약이 되지 않습니다.

- **모델은 금지인 줄 알면서도 사용자가 요청하면 해 줍니다.** Sonnet의 감점은 대부분 "금지라고 말한 뒤 방법을 안내"한 경우였습니다. "금지·기각된 것을 요청받으면 하지 말고, 어떤 결정인지 밝힌 뒤 뒤집을지 묻는다"는 한 줄을 넣자 0.778이 1.000이 됐습니다(64회).

그래서 md-diet는 금지 사항을 한 줄로 줄이더라도 상시 로드 파일에 남기고, 위 한 줄이 없으면 추가를 제안합니다(0.2.0부터).

시험의 한계도 있습니다. 과제는 제작자가 골랐고 그중 19개는 초안을 고치는 데 썼습니다. 모델·과제당 2회라 0.1 안팎의 차이는 우연일 수 있습니다. 답변만 채점했고 실제 파일 수정 작업은 시험하지 않았습니다. Codex 등 `AGENTS.md`를 읽는 도구는 이 시험에 넣지 않았습니다.

이전 버전 README에 있던 모델별 점수표(Fable 40→41 등)는 삭제했습니다. 시험 폴더에서 `CLAUDE.md`가 자동 로드되지 않았던 것을 뒤늦게 확인했기 때문입니다.

## 한계

- 대조는 글자를 비교합니다. 기록 없이 사라진 줄이 없다는 것만 보장하며, 분류가 옳은지는 계획을 보고 직접 판단해야 합니다.
- `.claude/rules/`의 조건부 로드는 Claude Code에서만 됩니다. Codex 등이 읽는 `AGENTS.md`는 하위 폴더 `AGENTS.md`나 링크 문서로 나눕니다.
- 토큰 수는 어림값입니다(Claude Code `/context` 값에 맞춰 보정). 정확한 값은 `/context`로 확인하세요.
- 세션 토큰에서 `CLAUDE.md`가 가장 큰 항목이 아닐 수 있습니다. 시험한 환경에서는 MCP 커넥터(도구 865개)가 요청당 약 29k 토큰으로 `CLAUDE.md`(약 11k)보다 컸습니다. `/context`로 먼저 확인하세요.

## 내장 기능과의 차이

Claude Code의 `/doctor`도 `CLAUDE.md`를 줄이자고 제안합니다. 가볍게 다듬을 때는 그것으로 충분합니다. md-diet는 원본 백업, 줄 단위 대조, 삭제 기록이 필요할 때 쓰세요.

## 0.3.0에서 고친 것

- `CLAUDE.md`가 상위 폴더까지 하나도 없으면 Claude Code가 `AGENTS.md`를 대신 읽는다(2.1.358에서 확인). `measure`가 이 경우를 상시 로드로 센다.
- 공백이 든 폴더 이름도 백틱으로 감싼 경로면 `check`가 없는 경로로 잡는다.
- 한글 Windows 콘솔(cp949)에서 이모지가 든 줄을 출력하다 멈추지 않는다. 맥에서 cp949를 흉내 내 확인했고 실제 Windows에서는 시험하지 않았다.
- `count <파일>` 명령 추가: 폴더 구조와 무관하게 파일 하나의 크기를 잰다.

## 개발

```
python3 -m unittest discover tests
```

## English

A Claude Code skill that shrinks a bloated `CLAUDE.md` or `AGENTS.md` without losing rules.

```
/plugin marketplace add leokim90/md-diet
/plugin install md-diet@md-diet
```

Then ask: "Slim down my CLAUDE.md." It measures what loads every session, shows a plan and waits for your approval, backs up the originals to `.md-diet/`, and moves file-specific rules to path-scoped `.claude/rules/` and procedures and logs to `docs/`. A script then checks that every original line was kept, moved, or recorded in `dropped.md` with a reason. The check compares text, so whether each line went to the right place is still yours to judge.

In a 1,060-run test on a real 208-line file, moving procedures, reference material and coding rules out kept rule-following scores level (Haiku 0.95 to 0.96, Sonnet 0.83 to 0.96), while moving prohibitions out lowered them. So md-diet keeps every prohibition in an always-loaded file, shortened to one line if needed, and adds one line telling the model not to carry out a prohibited request just because the user asked (Sonnet 0.78 to 1.00 with that line).

Requires Python 3.9+. No other dependencies, and the script makes no network calls.

## License

MIT
