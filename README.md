# md-diet

길어진 `CLAUDE.md`와 `AGENTS.md`를 **규칙을 잃지 않고** 줄여 주는 Claude Code 스킬입니다. [English](#english)

이 파일들은 세션을 열 때마다 통째로 로드됩니다. 길수록 컨텍스트를 먹고, 정작 중요한 규칙이 묻힙니다. md-diet는 모든 줄을 셋 중 하나로 보냅니다.

- **남기기:** 거의 모든 작업에 필요한 규칙과 사고를 막는 금지 사항
- **옮기기:** 특정 파일에만 필요한 규칙은 `.claude/rules/`(해당 파일을 읽을 때만 로드), 절차와 결정 로그는 `docs/`
- **삭제 기록에 적기:** 파일 트리, 일반론, 중복, 없는 명령. 이유와 함께 `dropped.md`에 남습니다

## 설치

Claude Code에서 두 줄을 차례로 입력합니다.

```
/plugin marketplace add leokim90/md-diet
/plugin install md-diet@md-diet
```

첫 줄에서 SSH 오류가 나면 주소를 `https://github.com/leokim90/md-diet.git`으로 바꿔 입력하세요.

Python 3.9 이상이 필요합니다. 다른 패키지는 필요 없고, 스크립트는 네트워크를 쓰지 않습니다.

플러그인 없이 쓰려면 `skills/md-diet` 폴더를 통째로 `~/.claude/skills/`에 복사하세요.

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
| 매 세션 로드되는 양(어림) | 약 2,690토큰 | 약 350토큰 |
| 행방을 모르는 줄 | - | 0 |

결정 로그 60줄 속에 묻힌 "운영 DB는 회계팀과 공유, 먼저 알리지 않고 마이그레이션 금지"는 `CLAUDE.md`로 올라왔습니다. 한 번 시험한 결과이고, 프로젝트마다 다릅니다.

### 줄인 뒤에도 규칙을 지키는가

같은 프로젝트의 줄이기 전후 버전에서 같은 과제(API 파일 작성, 화면 파일 작성, 운영 질문 6개)를 시켰습니다. 어느 쪽 결과인지 가린 채 Opus와 GPT가 각각 채점했고, 점수는 둘의 평균입니다.

| 모델 | 전 | 후 |
|---|---|---|
| Claude Fable 5.2 | 40.0/42 | 41.0/42 |
| Claude Opus 5.6 | 42.0/42 | 41.0/42 |
| Claude Sonnet 5.6 | 39.0/42 | 40.0/42 |
| Claude Haiku 5.5 | 40.5/42 | 41.0/42 |
| GPT (`gpt-6-luna`, Codex) | 73.0/84 | 75.5/84 |
| Gemini Helium·Hydrogen (agy, 질문 과제만) | 28.0/28 | 28.0/28 |

품질 저하는 보이지 않았습니다. 1~2점 차이는 우연일 수 있어 "좋아졌다"고 볼 근거는 아닙니다. 작은 가상 프로젝트 하나에서 모델·과제당 2회(GPT는 4회)만 시험했습니다. Gemini의 코드 작성은 사용 한도 때문에 비교하지 못했습니다.

GPT는 배포 절차를 물었을 때 옮겨진 문서를 열지 않고 "문서를 읽어야 한다"고만 답한 적이 있습니다(12회 중 1회). 매번 꼭 지켜야 하는 내용은 루트 파일에 남기세요.

## 한계

- 대조는 글자를 비교합니다. 기록 없이 사라진 줄이 없다는 것만 보장하며, 분류가 옳은지는 계획을 보고 직접 판단해야 합니다.
- `.claude/rules/`의 조건부 로드는 Claude Code에서만 됩니다. Codex 등이 읽는 `AGENTS.md`는 하위 폴더 `AGENTS.md`나 링크 문서로 나눕니다.
- 토큰 수는 어림값입니다. 정확한 값은 Claude Code의 `/context`로 확인하세요.

## 내장 기능과의 차이

Claude Code의 `/doctor`도 `CLAUDE.md`를 줄이자고 제안합니다. 가볍게 다듬을 때는 그것으로 충분합니다. md-diet는 원본 백업, 줄 단위 대조, 삭제 기록이 필요할 때 쓰세요.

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

Requires Python 3.9+. No other dependencies, and the script makes no network calls.

## License

MIT
