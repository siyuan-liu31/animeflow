# AnimeFlow · 애니메이션 편집, 줄거리 해설과 MV 제작

[简体中文](README.md) · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md)

작업에 맞는 스킬을 개별 설치할 수 있습니다.

- [`$jianying-anime-edit`](skills/jianying-anime-edit/SKILL.md)는 레퍼런스의 컷과 동작에 맞춰 편집합니다.
- [`$anime-recap`](skills/anime-recap/SKILL.md)은 신작 소개와 여러 시즌의 줄거리 해설에 대본, 원음, 자막을 연결합니다.
- [`$anime-mv`](skills/anime-mv/SKILL.md)는 보유한 음원에 동작과 가사 자막을 맞춥니다.

**[AnimeFlow v0.2.0 스킬 3종 다운로드](https://github.com/siyuan-liu31/animeflow/releases/download/v0.2.0/animeflow-0.2.0-skills.zip)** · [릴리스 노트 및 체크섬](https://github.com/siyuan-liu31/animeflow/releases/tag/v0.2.0)

압축을 푼 뒤 `skills/`에서 필요한 폴더를 통째로 프로젝트의 `.agents/skills/`에 복사하고 새 Codex 세션을 여세요. 업데이트 전에 로컬 변경 사항을 백업하세요.

[타임라인과 자막 검증](docs/llm-wiki.md)을 사용하려면 `shared/`와 `skills/`를 같은 위치에 두세요. 내장 텍스트 자막을 추출하려면 `ffmpeg`가 필요합니다.

## 레퍼런스 편집 예시

**내 영상으로 레퍼런스의 리듬을 살려 보세요.** Codex가 컷 전환 시점을 찾고 동작이 자연스럽게 이어지는 장면을 고릅니다. 첫 가편집본부터 필터와 색보정을 적용해 색감과 박자를 함께 확인할 수 있습니다.

[설치](#설치) · [첫 8초 편집하기](#사용-예시) · [검토 과정](#검토-과정) · [도구 설정 안내 중국어판](skills/jianying-anime-edit/references/tools.md) · [변경 기록 중국어판](CHANGELOG.md)

![완성본의 세 구간을 나란히 재생하는 무음 미리보기](docs/showcase/showcase.webp)

*완성작 《心动定格》의 서로 다른 세 구간을 나란히 배치했습니다. 소리는 포함하지 않았습니다.*

**후반 작업으로 얼마나 달라질까요?** [VCut Studio의 전후 비교](https://github.com/siyuan-liu31/vcut-studio/blob/main/README.ko.md#화질-비교)에서 돌아보는 동작과 눈매의 선을 확인하세요. 태그나 스크린샷으로 내 영상을 찾으려면 [VCut을 설치](https://github.com/siyuan-liu31/vcut-studio/blob/main/README.ko.md#소스에서-빌드)하고 로컬 폴더의 색인을 만드세요.

## 검토 과정

1. **가편집본을 확인합니다.** 등장인물, 장면 순서, 소리, 박자에 맞춘 컷 전환, 속도 변화, 필터와 색감을 검토합니다. 수정을 요청하면 먼저 새 가편집본을 받습니다.
2. **승인 후 장면별로 후반 작업을 합니다.** 선택한 원본에서 필터, 색보정, 자막, 효과를 적용하기 전의 영상을 가져옵니다. 두 작업이 모두 필요하다면 SVFI로 프레임을 보간한 뒤 승인한 속도 곡선에 따라 프레임을 골라 Topaz로 업스케일합니다.
3. **완성본을 대조합니다.** 처리한 장면을 타임라인에 다시 넣고 승인한 필터와 색보정을 복원한 뒤 자막과 효과를 추가합니다. 가편집본과 비교해 동작 타이밍, 컷 전환 시점, 영상과 소리의 동기화를 확인합니다.

## 설치

스킬만 따로 설치할 수 있습니다. 剪映(Jianying), SVFI, Topaz는 필요한 기능에 따라 별도로 준비하세요. 스킬 지침과 참고 문서는 중국어로 작성되어 있습니다.

### GitHub CLI로 설치하기

대상 프로젝트의 Git 저장소에서 실행하세요. `gh skill`을 지원하는 GitHub CLI가 필요합니다.

아래 명령으로 세 가지 스킬을 모두 설치합니다. 하나만 설치하려면 `--all` 대신 `jianying-anime-edit`, `anime-recap`, `anime-mv` 중 하나를 입력하세요.

```sh
gh skill install siyuan-liu31/animeflow --all --agent codex --scope project
```

모든 프로젝트에서 사용하려면 `--scope project`를 `--scope user`로 바꾸세요. GitHub CLI로 설치한 스킬은 `gh skill update jianying-anime-edit`로 업데이트할 수 있습니다.

### 수동으로 설치하기

1. [소스 코드 ZIP](https://github.com/siyuan-liu31/animeflow/archive/refs/heads/main.zip)을 내려받아 압축을 풉니다.
2. 스크립트와 참고 문서를 포함한 `skills/jianying-anime-edit` 폴더 전체를 대상 프로젝트의 `.agents/skills/`에 복사합니다.
3. `.agents/skills/jianying-anime-edit/SKILL.md` 파일이 있는지 확인하고 해당 프로젝트에서 새 Codex 세션을 엽니다.

## 사용 예시

파일 및 폴더 이름은 실제 환경에 맞게 바꾸세요. 처음에는 짧은 구간부터 시도해 보세요.

> $jianying-anime-edit 로 레퍼런스 영상을 분석하고 ‘소재’ 폴더에서 서로 다른 캐릭터를 골라 첫 8초를 가편집해 줘. 긴 컷과 짧은 컷의 리듬을 살리고 인물이 바뀔 때 시선과 달리는 방향을 맞춰 줘. 필터와 색보정을 적용한 자막 없는 가편집본과 컷 전환 시점 목록을 보여 주고 내 승인을 기다려 줘.

기존 편집본의 일부만 수정할 때는 각 버전에서 어떤 요소를 살릴지 알려 주세요.

> $jianying-anime-edit 로 두 버전을 비교해 줘. 카메라 움직임은 2차 편집본을 유지하고 돌아서는 동작은 더 자연스러운 3차 편집본을 써 줘. 기존 버전을 보존하고 12초부터 16초까지만 수정해 줘. 이후 컷도 여전히 박자에 맞는지 확인해 줘.

## 도구와 요구 사항

| 작업 | 도구와 범위 |
| --- | --- |
| 장면 분석, 속도 변화 및 전환 설계 | Codex가 [스킬 지침](skills/jianying-anime-edit/SKILL.md)에 따라 화면과 컷 전환 시점을 확인합니다. 분석과 내보내기 기능은 로컬 환경에서 사용할 수 있는 도구에 따라 달라집니다. |
| 소재 검색 | [inventory.py](skills/jianying-anime-edit/scripts/inventory.py)는 폴더와 CSV, TSV, JSON, JSONL 목록을 읽고 사용자 지정 열 이름을 지원합니다. 경로와 기존 태그를 검색하므로 인물과 동작은 영상으로 확인하세요. |
| 타임라인 검증 | [timeline.py](skills/jianying-anime-edit/scripts/timeline.py)는 확정된 프레임 번호로 컷 전환 시점 목록을 만들고 지원되는 Jianying 프로젝트 ZIP과 고정 프레임 레이트 영상을 검사합니다. |
| Jianying 프로젝트 작성 | Jianying 프로젝트에는 기본적으로 VCut을 사용합니다. 편집 프로그램, 렌더링 엔진, 영상 라이브러리는 포함되어 있지 않습니다. |

두 스크립트는 Python 3.10 이상의 표준 라이브러리를 사용합니다. 미디어 정보 조회와 완성본 타임스탬프 검사에는 `ffprobe`도 필요합니다. 아래 테스트에는 영상 파일이 필요하지 않습니다.

## 테스트와 피드백

저장소 최상위 폴더에서 실행하세요. 사용자 지정 열 이름, 같은 이름의 파일, 누락된 영상, 분수 프레임 레이트, 컷 시점 변경, 프로젝트 리소스 누락을 검사합니다.

```sh
python3 -m unittest discover -s tests -v
```

[이슈를 등록할 때](https://github.com/siyuan-liu31/animeflow/issues)는 프레임 레이트, 시간 구간, 예상한 결과와 실제 동작을 적어 주세요. 가상의 파일 이름으로 간단한 재현 예시를 만들고 개인 영상, 폴더 목록, 계정 정보, 프로젝트 전체 파일은 공개하지 마세요.

## 라이선스

코드와 스킬에는 [MIT 라이선스](LICENSE)가 적용됩니다. 무음 미리보기는 비상업적 전시 용도로만 허가되었으며 MIT 라이선스 적용 대상에서 제외됩니다. 편집 권한이 있는 소재를 사용하세요.
