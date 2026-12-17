# 漫剪 Skill · Jianying Anime Edit

用一条参考视频和自己的素材库，让 Codex 帮你拆解镜头节奏、选择替代画面、安排动作衔接，并复查剪映时间线。

比如，参考片连续切换了几个向右跑的人，第三镜只停一瞬。把每一镜都剪成同样长，短拍就会消失。这个 Skill 会引导 Codex 先标出每镜的实际时长，再看跑向、眼线和摆臂能否接上。换成另一套素材库，选镜依据仍然适用。

[安装](#安装) · [使用示例](#使用示例) · [剪辑方法](skills/jianying-anime-edit/references/edit.md) · [工具参数](skills/jianying-anime-edit/references/tools.md) · [更新记录](CHANGELOG.md)

## 安装

### 用 GitHub CLI 安装到当前项目

在目标项目的 Git 仓库里运行。需要支持 `gh skill` 的 GitHub CLI。

```sh
gh skill install siyuan-liu31/manjian-skill jianying-anime-edit --agent codex --scope project
```

如需在本机所有项目中使用，将 `--scope project` 改为 `--scope user`。用 GitHub CLI 安装后，可运行 `gh skill update jianying-anime-edit` 获取更新。

### 手动安装

1. [下载源代码 ZIP](https://github.com/siyuan-liu31/manjian-skill/archive/refs/heads/main.zip) 并解压。
2. 把 `skills/jianying-anime-edit` 整个目录复制到目标项目的 `.agents/skills/`。保留其中的脚本和参考页。
3. 确认 `.agents/skills/jianying-anime-edit/SKILL.md` 存在，在目标项目中新开 Codex 会话。

## 使用示例

把文件名和路径替换成自己的。第一次使用时可以只试剪一小段。

> 用 $jianying-anime-edit 分析我附上的参考片，从「素材」目录选不同角色，先试剪开头 8 秒。保留原片的长短拍，换人时对齐眼睛位置和跑步方向。先给我看无字幕版和切点表。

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

欢迎提交 [Issue](https://github.com/siyuan-liu31/manjian-skill/issues)。反馈剪辑问题时，请给出帧率、时间段、预期效果和实际表现。请用模拟文件名和最小示例，避免上传私人素材、目录清单、账号信息或完整草稿。

## 许可证

[MIT](LICENSE)。请自行准备有权使用的素材。
