# md-diet 빠른 시작

길어진 `CLAUDE.md`·`AGENTS.md`를 규칙을 잃지 않고 줄이는 Claude Code 스킬입니다. Python 3.9 이상이 필요하고, 다른 설치물은 없습니다.

## 1. 설치하지 않고 크기만 재 보기

압축을 푼 폴더 경로를 넣어 프로젝트 폴더에서 실행합니다. 읽기만 하고 아무것도 바꾸지 않습니다.

```
python3 <압축 푼 폴더>/skills/md-diet/scripts/diet.py measure
```

매 세션 로드되는 파일과 필요할 때만 로드되는 파일이 토큰 어림값과 함께 나옵니다.

## 2. 설치

맥·리눅스는 압축을 푼 폴더에서 실행합니다.

```
sh install.sh
```

윈도우는 `skills\md-diet` 폴더를 통째로 `%USERPROFILE%\.claude\skills\` 아래에 복사합니다.

## 3. 사용

Claude Code를 새로 열고 프로젝트 폴더에서 이렇게 말합니다.

> CLAUDE.md가 너무 길어. 줄여줘

계획을 먼저 보여 주고, 승인하기 전에는 파일을 고치지 않습니다. 고치기 전에 원본을 `.md-diet/<시각>/`에 백업합니다. 되돌리려면 그 폴더의 `CLAUDE.md.orig`를 `CLAUDE.md`로 복사합니다.

## 알아둘 점

- 금지 사항은 줄이더라도 매 세션 로드되는 파일에 남깁니다. 옮기면 모델이 놓치는 것을 시험으로 확인했습니다.
- 스크립트는 네트워크를 쓰지 않습니다.
- 자세한 설명과 시험 결과: https://github.com/leokim90/md-diet
- Claude 데스크톱 채팅이나 Cowork에서 쓰려면 이 묶음 대신 `md-diet-chat-<버전>.zip`을 받아 설정의 스킬 업로드에 올립니다.
