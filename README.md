# AnimeFlow · Codex 漫剪工作流

[简体中文](README.md) · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md)

**[下载 AnimeFlow v0.1.0 技能包](https://github.com/siyuan-liu31/animeflow/releases/download/v0.1.0/animeflow-0.1.0-skill.zip)** · [版本说明与校验值](https://github.com/siyuan-liu31/animeflow/releases/tag/v0.1.0)

解压后，把整个 `jianying-anime-edit` 文件夹放进项目的 `.agents/skills/`，再新开 Codex 会话。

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

```sh
gh skill install siyuan-liu31/animeflow jianying-anime-edit --agent codex --scope project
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
| 剪映草稿 | 需要本地剪映环境及对应的草稿工具，例如 `cutcli`。本仓库不附带剪映、剪辑引擎或素材库。 |

两个脚本使用 Python 3.10+ 标准库。探测媒体信息和检查成片时间戳时还需 `ffprobe`。仅做下方测试无需准备视频。

## 验证与反馈

在本仓库根目录运行离线测试，覆盖自定义列名、同名文件、缺失素材、分数帧率、切点漂移和资源缺失。

```sh
python3 -m unittest discover -s tests -v
```

欢迎提交 [Issue](https://github.com/siyuan-liu31/animeflow/issues)。反馈剪辑问题时，请给出帧率、时间段、预期效果和实际表现。请用模拟文件名和最小示例，避免上传私人素材、目录清单、账号信息或完整草稿。

## 许可证

代码和 Skill 采用 [MIT](LICENSE)。README 中的静音预览仅获授权用于非商用展示，不在 MIT 授权范围内。请自行准备有权使用的素材。
