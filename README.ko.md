<p align="center">
  <img src="docs/brand/animeflow.svg" width="184" height="184" alt="필름과 네 갈래 별로 A를 표현한 AnimeFlow 로고">
</p>

<h1 align="center">AnimeFlow</h1>

<p align="center"><strong>애니메이션 편집, 줄거리 해설과 MV 제작</strong></p>

<p align="center">
  <a href="README.md">English</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a>
</p>

작업에 맞는 스킬을 개별 설치할 수 있습니다.

- [`$jianying-anime-edit`](skills/jianying-anime-edit/SKILL.zh-CN.md)는 레퍼런스의 컷과 동작에 맞춰 편집합니다.
- [`$anime-recap`](skills/anime-recap/SKILL.zh-CN.md)은 신작 소개와 여러 시즌의 줄거리 해설에 대본, 원음, 자막을 연결합니다.
- [`$anime-news-daily`](skills/anime-news-daily/SKILL.zh-CN.md)는 애니메이션 공식 발표를 확인하고 일일 소식의 대본, 자막과 영상 전달을 준비합니다.
- [`$douyin-publish`](skills/douyin-publish/SKILL.zh-CN.md)는 더우인용 가로·세로 표지, 챕터, 예약 게시와 시리즈 순서를 확인합니다. v0.9.0 ZIP에 포함되어 있습니다.
- [`$anime-mv`](skills/anime-mv/SKILL.zh-CN.md)는 보유한 음원에 동작과 가사 자막을 맞춥니다.

**[AnimeFlow v0.9.0 스킬 5종 다운로드](https://github.com/siyuan-liu31/animeflow/releases/download/v0.9.0/animeflow-0.9.0-skills.zip)** · [릴리스 노트 및 체크섬](https://github.com/siyuan-liu31/animeflow/releases/tag/v0.9.0)

**v0.9.0 · MV 마무리.** [컷별로 프레임을 선택하고 동작을 박자에 맞춘 뒤](skills/anime-mv/references/markers.md#native-frame-selection-and-interpolation) [투명 제목과 가사 레이어](skills/anime-mv/references/finishing.md)를 추가할 수 있습니다.

**네 가지 편집 스타일.** [입체적인 타격 연출](skills/jianying-anime-edit/references/impact.md)에서는 타격 순간을 비트에 맞춥니다. 시선이 머무는 컷과 동작을 이어 붙이는 컷을 비교하고, 레퍼런스의 속도 변화를 원본에 맞춰 보세요. 보간 전 원본 프레임을 확인할 수 있습니다. [편집 안내](skills/jianying-anime-edit/references/edit.zh-CN.md) · [효과](skills/jianying-anime-edit/references/effects.zh-CN.md)

**[색상 스타일 저장 및 재사용](#색상-스타일)**

압축을 푼 뒤 `skills/`에서 필요한 폴더를 통째로 프로젝트의 `.agents/skills/`에 복사하고 새 Codex 세션을 여세요. 업데이트 전에 로컬 변경 사항을 백업하세요.

[타임라인과 자막 검증](docs/llm-wiki.md)을 사용하려면 `shared/`와 `skills/`를 같은 위치에 두세요. 내장 텍스트 자막을 추출하려면 `ffmpeg`가 필요합니다.

## 레퍼런스 편집 예시

**내 영상으로 레퍼런스의 리듬을 살려 보세요.** 가편집본은 원래 색상을 유지한 채 동작과 박자를 확인합니다.

[설치](#설치) · [첫 8초 편집하기](#사용-예시) · [검토 과정](#검토-과정) · [도구 설정 안내 중국어판](skills/jianying-anime-edit/references/tools.zh-CN.md) · [변경 기록 중국어판](CHANGELOG.md)

![완성본의 세 구간을 나란히 재생하는 무음 미리보기](docs/showcase/showcase.webp)

*완성작 《心动定格》의 서로 다른 세 구간을 나란히 배치했습니다. 소리는 포함하지 않았습니다.*

[같은 장면의 원본, 2배, 4K 영상을 비교하세요. 슬로 모션, 가림 구간의 잔상과 18회 측정 결과도 확인할 수 있습니다.](https://github.com/siyuan-liu31/vcut-studio/tree/v0.7.1/docs/benchmarks/anime-4k)

## 검토 과정

1. **가편집본 확인.** 원래 색상을 유지한 채 표정, 동작, 소리와 컷 전환을 확인합니다.
2. **승인 후 작업.** 원본에 색보정을 한 번만 적용합니다. 필요하면 원본 해상도에서 RIFE 4.26으로 프레임을 보간한 뒤 AnimeVideo V3로 4K까지 확대합니다.
3. **완성본 검토.** 자막과 효과를 넣고 승인본과 동작, 컷 전환, 오디오 타이밍을 비교합니다.

## 설치

필요한 스킬만 설치할 수 있습니다. 지침과 참고 문서는 영어와 중국어로 제공됩니다. 장면을 기획할 때는 모델이 필요 없습니다. 剪映을 사용할 경우 별도로 설치하세요.

### GitHub CLI로 설치하기

대상 프로젝트의 Git 저장소에서 실행하세요. `gh skill`을 지원하는 GitHub CLI가 필요합니다.

아래 명령으로 저장소 소스의 모든 스킬을 설치합니다. 하나만 설치하려면 `--all` 대신 `anime-news-daily`와 같은 스킬 이름을 입력하세요. 같은 이름의 개인 스킬이 있으면 별도의 Git 프로젝트에서 시험하세요.

```sh
gh skill install siyuan-liu31/animeflow --all --agent codex --scope project
```

모든 프로젝트에서 사용하려면 `--scope project`를 `--scope user`로 바꾸세요. GitHub CLI로 설치한 스킬은 `gh skill update jianying-anime-edit`로 업데이트할 수 있습니다. 이전 버전 고정을 해제하고 업데이트하려면 `gh skill update jianying-anime-edit --unpin`을 사용하세요. 이 버전으로 고정하려면 `--pin v0.9.0`을 추가하세요.

### 수동으로 설치하기

1. [스킬 패키지 ZIP](https://github.com/siyuan-liu31/animeflow/releases/download/v0.9.0/animeflow-0.9.0-skills.zip) · [SHA256SUMS](https://github.com/siyuan-liu31/animeflow/releases/download/v0.9.0/SHA256SUMS)
2. ZIP 또는 저장소 소스에서 필요한 스킬 폴더 전체를 대상 프로젝트의 `.agents/skills/`에 복사합니다. 일일 애니메이션 소식에는 `skills/anime-news-daily`를 사용합니다.
3. `.agents/skills/jianying-anime-edit/SKILL.md` 파일이 있는지 확인하고 해당 프로젝트에서 새 Codex 세션을 엽니다.

## 색상 스타일

편집 스킬과 별도로 [VCut Studio v0.9.0](https://github.com/siyuan-liu31/vcut-studio/releases/tag/v0.9.0)과 FFmpeg를 설치하고 PATH에 vcut을 추가하세요. ref.mp4와 shot.mp4를 레퍼런스 영상과 원본 영상으로 바꾸세요. 기본 모드에는 모델이 필요 없습니다.

```sh
vcut version
vcut deps color
vcut color style save Night --reference ref.mp4 --run
vcut color style list
vcut color preview shot.mp4 --style Night --output review.html --run
```

review.html에서 강도를 비교하고 승인한 설정을 JSON으로 저장하세요. 처음에는 라이브러리가 비어 있습니다. `vcut color style default Night --run`을 실행하면 이후 소스를 생략한 색 보정에 Night가 적용됩니다. 마무리 단계에서는 승인된 JSON을 `--grade`로 지정하세요.

[설치 및 가져오기](https://github.com/siyuan-liu31/vcut-studio/blob/v0.9.0/docs/color.md#本机调色风格库) · [선택적 CLIP 및 YOLOX 모델](https://github.com/siyuan-liu31/vcut-studio/blob/v0.9.0/docs/color.md#安装可选模型)

## 로컬 4K 후반 작업(선택)

[VCut Studio v0.9.0](https://github.com/siyuan-liu31/vcut-studio/releases/tag/v0.9.0) · [모델 설치](https://github.com/siyuan-liu31/vcut-studio/blob/v0.9.0/docs/anime.md) · [단계별 명령](skills/jianying-anime-edit/references/tools.zh-CN.md#用-vcut-精修到-4k)

VCut을 PATH에 추가한 뒤 기존 모델을 먼저 확인하세요. 스킬 ZIP에는 모델이 없습니다. 마지막 줄은 무음 3D 장면의 처리 계획을 보여 줍니다. 확인 후 `--run`을 추가하세요. 오디오가 있으면 `--mute`를 명시하고 편집에 쓸 원본 오디오를 보관하세요.

```sh
vcut version
vcut deps anime
vcut enhance input.mp4 output.mp4 --engine anime --style 3d
```

2D는 `--style 2d`로 모델 출력 100%를 사용합니다. 3D와 유형 미지정 시 모델 출력 70%에 일반 확대 영상 30%를 섞습니다. 속도 변화가 있으면 `interpolate` 후 편집기에서 프레임을 선택하고 `upscale`을 실행하세요. 두 명령 모두 `--engine anime`를 지정합니다. `vcut help interpolate`에 `--curve`가 표시되면 미리보기 CSV를 같은 원본에 적용해 4K로 출력할 수 있습니다. 결과 영상은 1배속으로 배치하세요.

> $jianying-anime-edit 승인한 장면만 4K로 다듬어 주세요. 기존 타이밍, 오디오, 색보정을 유지하고 비교 영상과 처리 시간을 보여 주세요.

## 사용 예시

파일 및 폴더 이름은 실제 환경에 맞게 바꾸세요. 처음에는 짧은 구간부터 시도해 보세요.

> $jianying-anime-edit 로 레퍼런스 영상을 분석하고 ‘소재’ 폴더에서 서로 다른 캐릭터를 골라 첫 8초를 가편집해 줘. 긴 컷과 짧은 컷의 리듬을 살리고 인물이 바뀔 때 시선과 달리는 방향을 맞춰 줘. 원래 색상을 유지한 자막 없는 가편집본과 컷 전환 시점 목록을 보여 주고 내 승인을 기다려 줘.

기존 편집본의 일부만 수정할 때는 각 버전에서 어떤 요소를 살릴지 알려 주세요.

> $jianying-anime-edit 로 두 버전을 비교해 줘. 카메라 움직임은 2차 편집본을 유지하고 돌아서는 동작은 더 자연스러운 3차 편집본을 써 줘. 기존 버전을 보존하고 12초부터 16초까지만 수정해 줘. 이후 컷도 여전히 박자에 맞는지 확인해 줘.

## 도구와 요구 사항

| 작업 | 도구와 범위 |
| --- | --- |
| 장면 분석, 속도 변화 및 전환 설계 | Codex가 [스킬 지침](skills/jianying-anime-edit/SKILL.zh-CN.md)에 따라 화면과 컷 전환 시점을 확인합니다. 분석과 내보내기 기능은 로컬 환경에서 사용할 수 있는 도구에 따라 달라집니다. |
| 소재 검색 | [inventory.py](skills/jianying-anime-edit/scripts/inventory.py)는 폴더와 CSV, TSV, JSON, JSONL 목록을 읽고 사용자 지정 열 이름을 지원합니다. 경로와 기존 태그를 검색하므로 인물과 동작은 영상으로 확인하세요. |
| 타임라인 검증 | [timeline.py](skills/jianying-anime-edit/scripts/timeline.py)는 확정된 프레임 번호로 컷 전환 시점 목록을 만들고 지원되는 Jianying 프로젝트 ZIP과 고정 프레임 레이트 영상을 검사합니다. |
| Jianying 프로젝트 작성 | Jianying 프로젝트에는 기본적으로 VCut을 사용합니다. 편집 프로그램, 렌더링 엔진, 영상 라이브러리는 포함되어 있지 않습니다. |
Python 3.10 이상을 사용합니다. 원본 검증에는 FFmpeg와 ffprobe, 움직임 분석에는 VCut v0.7.1 이상과 애니메이션용 Python 환경이 필요합니다.
두 스크립트는 Python 3.10 이상의 표준 라이브러리를 사용합니다. 미디어 정보 조회와 완성본 타임스탬프 검사에는 `ffprobe`도 필요합니다. 아래 테스트에는 영상 파일이 필요하지 않습니다.

## 테스트와 피드백

저장소 최상위 폴더에서 실행하세요. 사용자 지정 열 이름, 같은 이름의 파일, 누락된 영상, 분수 프레임 레이트, 컷 시점 변경, 프로젝트 리소스 누락을 검사합니다.

```sh
python3 -m unittest discover -s tests -v
```

[이슈를 등록할 때](https://github.com/siyuan-liu31/animeflow/issues)는 프레임 레이트, 시간 구간, 예상한 결과와 실제 동작을 적어 주세요. 가상의 파일 이름으로 간단한 재현 예시를 만들고 개인 영상, 폴더 목록, 계정 정보, 프로젝트 전체 파일은 공개하지 마세요.

## 라이선스

코드와 스킬에는 [MIT 라이선스](LICENSE)가 적용됩니다. 무음 미리보기는 비상업적 전시 용도로만 허가되었으며 MIT 라이선스 적용 대상에서 제외됩니다. 편집 권한이 있는 소재를 사용하세요.
