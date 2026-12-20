# AnimeFlow · 动漫剪辑、剧情解说与 MV

[简体中文](README.md) · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md)

按作品里最重要的时间线选模块。三个 Skill 可分别安装，已有的漫剪命令继续有效。

| 想做什么 | 入口 | 交付示例 |
| --- | --- | --- |
| 对齐参考片的运镜和卡点 | [`$jianying-anime-edit`](skills/jianying-anime-edit/SKILL.md) | 切点表、调色粗剪、审核后的精修版 |
| 讲清人物选择、新番或多季剧情 | [`$anime-recap`](skills/anime-recap/SKILL.md) | 完整口播、原声留位、可回查分镜与字幕 |
| 按已有音轨剪出故事 | [`$anime-mv`](skills/anime-mv/SKILL.md) | 动作落点、歌词时间、镜头表与节奏返修 |

> 用 $anime-recap 把这两季整理成一次回顾。先讲主角为什么入学，把他改变主意的那句话留给原声，标出出处。

> 用 $anime-mv 按我给的录音和镜头剪一支 MV。副歌保留转身的完整动作，检查第二次转身前的闪帧。

**[下载 AnimeFlow v0.2.0 三合一技能包](https://github.com/siyuan-liu31/animeflow/releases/download/v0.2.0/animeflow-0.2.0-skills.zip)** · [版本说明与校验值](https://github.com/siyuan-liu31/animeflow/releases/tag/v0.2.0)

解压后从 `skills/` 选择所需模块，将完整文件夹复制到项目的 `.agents/skills/`，再新开 Codex 会话。更新前先备份本地修改。

[联合检查](docs/llm-wiki.md)需要保留解压后的 `shared/` 和 `skills/` 目录结构。提取内封文本字幕需要 `ffmpeg`。

## 漫剪示例

**用自己的素材剪出参考片的节奏。** 让 Codex 拆出每个切点，按动作选镜，先交一版能看出色调和卡点的粗剪。

[安装 Skill](#安装) · [先试剪 8 秒](#使用示例) · [审片流程](#审片流程) · [工具参数](skills/jianying-anime-edit/references/tools.md) · [更新记录](CHANGELOG.md)

![成片选段，三组人物镜头并排静音播放](docs/showcase/showcase.webp)

*成片《心动定格》选段 · 三个时间段并排预览 · 静音*

**想看同一镜头精修前后的差别？** 去 [VCut Studio 看回头补帧和眼睛超分对比](https://github.com/siyuan-liu31/vcut-studio#画质对比)。需要从自己的硬盘找镜头时，按[安装说明](https://github.com/siyuan-liu31/vcut-studio#安装-vcut)装好命令行工具，建立本地素材库。

## 审片流程

1. **先看粗剪。** 在样片中确认选角、画面顺序、声音、卡点、变速、滤镜和调色。提出修改后先看新版粗剪。
2. **确认后精修。** 按通过版回取未叠滤镜、调色、字幕或特效的入选镜头。需要两步时先用 SVFI 补帧，按曲线选帧，再用 Topaz 超分。
3. **核对成片。** 回填时间线，恢复通过的滤镜和调色，添加字幕及特效。对照粗剪核对动作、切点和音画同步。

## 安装

本 Skill 可单独安装。剪映、SVFI 和 Topaz 按用途另行准备。

### 用 GitHub CLI 安装到当前项目

在目标项目的 Git 仓库里运行。需要支持 `gh skill` 的 GitHub CLI。

运行下列命令可安装全部三个模块。单独安装时，将 `--all` 换成 `jianying-anime-edit`、`anime-recap` 或 `anime-mv`。

```sh
gh skill install siyuan-liu31/animeflow --all --agent codex --scope project
```

如需在本机所有项目中使用，将 `--scope project` 改为 `--scope user`。用 GitHub CLI 安装后，可运行 `gh skill update jianying-anime-edit` 获取更新。

### 手动安装

1. [下载源代码 ZIP](https://github.com/siyuan-liu31/animeflow/archive/refs/heads/main.zip) 并解压。
2. 把 `skills/jianying-anime-edit` 整个目录复制到目标项目的 `.agents/skills/`。保留其中的脚本和参考页。
3. 确认 `.agents/skills/jianying-anime-edit/SKILL.md` 存在，在目标项目中新开 Codex 会话。

## 使用示例

把文件名和路径替换成自己的。第一次使用时可以只试剪一小段。

> 用 $jianying-anime-edit 分析参考片，从「素材」目录挑不同角色，先试剪开头 8 秒。保留长短拍，换人时对齐视线和跑步方向。带上滤镜和调色，给我看无字幕粗剪和切点表，等我确认。

已有版本也可以局部返修。

> 用 $jianying-anime-edit 对比两个版本。第二版的运镜更好，第三版的转身更连贯。只改 12 到 16 秒，保留旧稿，检查后面的卡点有没有漂移。

## 包含哪些工具

| 任务 | 工具与条件 |
| --- | --- |
| 拆分镜头、规划变速与转场 | [Skill 工作流](skills/jianying-anime-edit/SKILL.md) 引导 Codex 观察画面并定位切点。实际分析和导出取决于本机可用的媒体工具。 |
| 查找素材 | [inventory.py](skills/jianying-anime-edit/scripts/inventory.py) 读取文件夹或 CSV、TSV、JSON、JSONL 清单。可映射自定义列名。脚本只查路径和已有标签，角色与动作需要看画面确认。 |
| 校验时间线 | [timeline.py](skills/jianying-anime-edit/scripts/timeline.py) 接收已经确认的帧号，输出切点表，并可检查符合条件的剪映草稿 ZIP 和恒帧率视频。 |
| 剪映草稿 | 默认通过 VCut 操作剪映工程。本仓库不附带剪映、剪辑引擎或素材库。 |

两个脚本使用 Python 3.10+ 标准库。探测媒体信息和检查成片时间戳时还需 `ffprobe`。仅做下方测试无需准备视频。

## 验证与反馈

在本仓库根目录运行离线测试，覆盖自定义列名、同名文件、缺失素材、分数帧率、切点漂移和资源缺失。

```sh
python3 -m unittest discover -s tests -v
```

欢迎提交 [Issue](https://github.com/siyuan-liu31/animeflow/issues)。反馈剪辑问题时，请给出帧率、时间段、预期效果和实际表现。请用模拟文件名和最小示例，避免上传私人素材、目录清单、账号信息或完整草稿。

## 许可证

代码和 Skill 采用 [MIT](LICENSE)。README 中的静音预览仅获授权用于非商用展示，不在 MIT 授权范围内。请自行准备有权使用的素材。
