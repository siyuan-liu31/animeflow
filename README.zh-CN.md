<p align="center">
  <img src="docs/brand/animeflow.svg" width="184" height="184" alt="AnimeFlow 标志，胶片和四角星组成字母 A">
</p>

<h1 align="center">AnimeFlow</h1>

<p align="center"><strong>动漫剪辑、剧情解说、资讯与 MV</strong></p>

<p align="center">
  <a href="README.md">English</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a>
</p>

**从一段参考片开始，先看动作和卡点，再决定哪些镜头值得精修到 4K。** 已有解说稿或录音，也可以单独安装对应的 Skill。

**[下载 v0.9.0 技能包](https://github.com/siyuan-liu31/animeflow/releases/download/v0.9.0/animeflow-0.9.0-skills.zip)** · [安装与升级](#安装) · [4K 精修](#本地-4k-精修) · [版本与校验值](https://github.com/siyuan-liu31/animeflow/releases/tag/v0.9.0)

**v0.9.0 · MV 精修。** [逐镜选帧并固定动作落点](skills/anime-mv/references/markers.zh-CN.md#逐镜抽帧和补帧)，再给定稿叠加[透明歌名和随唱歌词](skills/anime-mv/references/finishing.zh-CN.md)。

**按风格选择漫剪方法。** 指定[唯美卡点流](skills/jianying-anime-edit/references/beauty.zh-CN.md)、[立体冲击流](skills/jianying-anime-edit/references/impact.zh-CN.md)、[情绪剧情流](skills/jianying-anime-edit/references/story.zh-CN.md)或[动态漫画流](skills/jianying-anime-edit/references/manga.zh-CN.md)，返修时沿用已选类型。可以直接用中文提问。

> 用 $jianying-anime-edit 做一条立体冲击流漫剪。让踢中的那帧落在重拍上，镜头随后回弹。后半段保留连续动作。

**[用参考视频建立自己的调色风格库](#调色风格库)**　先比较不同强度，再把通过的参数带到精修。

| 想做什么 | 入口 | 交付示例 |
| --- | --- | --- |
| 给一段音乐设计特效 | [特效池和使用方法](skills/jianying-anime-edit/references/effects.zh-CN.md) | 按起音选镜、跨人物接动作、正倒放和个人复盘 |
| 对齐参考片的运镜和卡点 | [`$jianying-anime-edit`](skills/jianying-anime-edit/SKILL.zh-CN.md) | 切点表、原色粗剪、审核后的精修版 |
| 讲清人物选择、新番或多季剧情 | [`$anime-recap`](skills/anime-recap/SKILL.zh-CN.md) | 完整口播、原声留位、可回查分镜与字幕 |
| 整理官宣并制作动漫资讯日报 | [`$anime-news-daily`](skills/anime-news-daily/SKILL.zh-CN.md) | 官方出处、口播与分镜、字幕、按日期保存的成片 |
| 在抖音发布成片或规划排期 | [`$douyin-publish`](skills/douyin-publish/SKILL.zh-CN.md) | 横竖封面、五个话题、章节与全文总结、合集和定时核验 |
| 按已有音轨剪出故事 | [`$anime-mv`](skills/anime-mv/SKILL.zh-CN.md) | 动作落点、歌词时间、镜头表与节奏返修 |

> 用 $jianying-anime-edit 对照这段参考片，把开门、回头、奔跑三个动作接起来。保留回头前的停顿，先给我看原色粗剪。

> 用 $anime-recap 把这两季整理成一次回顾。先讲主角为什么入学，把他改变主意的那句话留给原声，标出出处。

> 用 $anime-news-daily 查证今天的新番消息，给我三条官宣出处、一版口播和官方 PV 的原声留位。

> 用 $douyin-publish 把这三期成片按顺序定时发布到抖音。每天一条，跳过已有作品的日期，提交前核对合集和排期，提交后记录回执。

> 用 $anime-mv 按我给的录音和镜头剪一支 MV。副歌保留转身的完整动作，检查第二次转身前的闪帧。

## 漫剪示例

**用自己的素材剪出参考片的节奏。** 让 Codex 拆出每个切点，按动作选镜，先交一版保留原色的粗剪。

[安装 Skill](#安装) · [先试剪 8 秒](#使用示例) · [审片流程](#审片流程) · [工具参数](skills/jianying-anime-edit/references/tools.zh-CN.md) · [更新记录](CHANGELOG.md)

![成片选段，三组人物镜头并排静音播放](docs/showcase/showcase.webp)

*成片《心动定格》选段 · 三个时间段并排预览 · 静音*

**放大看眼线，慢放看转身。** [对比原片、2 倍和 4K](https://github.com/siyuan-liu31/vcut-studio/tree/v0.7.1/docs/benchmarks/anime-4k)，看看 3D 发丝、低帧率转身和快速遮挡的差异。评测附三段静音视频和 18 次计时。

## 参考运动迁移

> 用 $jianying-anime-edit 根据现有音轨和素材，先给我两种剪法。一种靠动作接剪，另一种尝试变速或回放。说明各自的情绪、选镜依据和风险，先不渲染。

执行参考分析或音轨特效规划需要 [VCut v0.9.0](https://github.com/siyuan-liu31/vcut-studio/releases/tag/v0.9.0)、FFmpeg 和动漫引擎 Python 环境。用 `vcut fx list` 看可用效果。仅做创意规划无需模型，自动建议需人工复核。个人复盘保存在本机，不随 Skill 分发。

[漫剪动效脚本](skills/jianying-anime-edit/scripts/motion.py) 读取参考运动，估算速度、回放和镜头变换，再扣除目标镜头已有的运动。可对比仅变速、跟参考运镜、冲击特写三版。需要支持 `vcut help motion` 的 VCut 构建。见[逐镜操作](skills/jianying-anime-edit/references/tools.zh-CN.md#参考运动与变速运镜)。

## 审片流程

1. **先看粗剪。** 在样片中确认选角、画面顺序、声音、卡点、变速和动作接点，保留原色。提出修改后先看新版粗剪。
2. **确认后精修。** 按通过版回取未叠滤镜、调色、字幕或特效的入选镜头。先调色并保存参数，再在源尺寸用 RIFE 4.26 补帧，按通过的速度曲线选帧，再用 AnimeVideo V3 超分到 4K。
3. **核对成片。** 回填时间线，复核色彩未重复套用，添加字幕及特效。对照粗剪核对动作、切点和音画同步。

## 安装

**抖音发布**已收录在技能包中。把 `skills/douyin-publish` 整个目录复制到项目的 `.agents/skills/` 下，再新开会话。离线可做排期预检，实际上传需要电脑操作工具和已登录的抖音创作者中心。

选下面任一种方式安装。只做拆片和剪辑规划时可以跳过模型安装。剪映工程操作需要另备剪映及对应连接器。[联合检查](docs/llm-wiki.md)需保留解压目录中 `shared/` 和 `skills/` 的相对位置。提取内封文本字幕还需 FFmpeg。

### 用 GitHub CLI 安装到当前项目

在目标项目的 Git 仓库里运行。需要支持 `gh skill` 的 GitHub CLI。

安装源码中的全部模块用 `--all`。只安装一个时，将 `--all` 换成模块名。已有同名个人 Skill 时，可在单独的 Git 项目中试装。

```sh
gh skill install siyuan-liu31/animeflow --all --agent codex --scope project
```

例如，只安装「动漫资讯日报」可运行 `gh skill install siyuan-liu31/animeflow anime-news-daily --agent codex --scope project`。安装本身无需配音账号、编辑器或调度设置。需要跨项目使用时，可以选择 `--scope user`。装完后新开 Codex 会话。

**已有安装**　先备份个人修改。通过 GitHub CLI 安装的漫剪 Skill 可用 `gh skill update jianying-anime-edit` 更新。曾用 `--pin` 固定旧版且希望跟随最新版时，用 `gh skill update jianying-anime-edit --unpin`。需要固定此版时，首次安装命令末尾加 `--pin v0.9.0`。

### 手动安装

1. [下载技能包 ZIP](https://github.com/siyuan-liu31/animeflow/releases/download/v0.9.0/animeflow-0.9.0-skills.zip)，按 [SHA256SUMS](https://github.com/siyuan-liu31/animeflow/releases/download/v0.9.0/SHA256SUMS) 核对后解压。
2. 将 ZIP 或仓库源码 `skills/` 下需要的模块文件夹完整复制到项目的 `.agents/skills/`。动漫资讯日报对应 `skills/anime-news-daily`。手动升级先备份旧目录，保留个人修改，再换入新目录。
3. 例如漫剪入口应为 `.agents/skills/jianying-anime-edit/SKILL.md`。在项目中新开 Codex 会话，用下面的示例试剪。

## 调色风格库

先安装漫剪 Skill，再单独安装 [VCut Studio v0.9.0](https://github.com/siyuan-liu31/vcut-studio/releases/tag/v0.9.0) 和 FFmpeg。将 vcut 加入 PATH，打开终端，把 ref.mp4 换成参考片、shot.mp4 换成干净的目标片。基础调色无需模型。

```sh
vcut version
vcut deps color
vcut color style save Night --reference ref.mp4 --run
vcut color style list
vcut color preview shot.mp4 --style Night --output review.html --run
```

打开 review.html 并排比较强度，选择合适的版本并保存参数。新装风格库为空。想在后续调色时复用 Night，可执行 `vcut color style default Night --run`，下次省略来源即可。只对当前片使用时保留 `--style Night`。普通剪辑、补帧和超分不自动套色。

[风格库安装、导入与切换](https://github.com/siyuan-liu31/vcut-studio/blob/v0.9.0/docs/color.md#本机调色风格库) · [CLIP 与 YOLOX 可选模型](https://github.com/siyuan-liu31/vcut-studio/blob/v0.9.0/docs/color.md#安装可选模型) · [粗剪与精修复用](skills/jianying-anime-edit/references/tools.zh-CN.md#参考视频调色)

> 用 $jianying-anime-edit 给这段素材套用 Night 风格，先交一版可比较强度的预览。保留原片，等我确认后再精修。

## 本地 4K 精修

精修时回到审核通过的原始选段。安装 [VCut Studio v0.9.0](https://github.com/siyuan-liu31/vcut-studio/releases/tag/v0.9.0) 并将 `vcut` 加入 PATH。已有模型先运行前两行检查，返回 `{"ready":["anime"]}` 即可复用。首次配置按[模型安装指南](https://github.com/siyuan-liu31/vcut-studio/blob/v0.9.0/docs/anime.md)准备 FFmpeg、Python 环境和两个模型。技能包不含引擎或权重。

用自己的静音短片替换 `input.mp4`。第三行预览 3D 镜头的处理计划。

```sh
vcut version
vcut deps anime
vcut enhance input.mp4 output.mp4 --engine anime --style 3d
```

只在授权输出静音文件、核对路径和规格后，在第三行末尾加 `--run`。输出为静音 MP4。输入含音轨时，确认允许静音后在预检和执行时都加 `--mute`，保留原声供回填。

| 镜头 | 参数 | 默认混合比例 |
| --- | --- | ---: |
| 2D 动漫 | `--style 2d` | 100% |
| 3D 动漫 | `--style 3d` | 70% |
| 类型不明 | 省略 `--style` | 70% |

70% 表示同一帧的模型输出占 70%，常规放大画面占 30%。例如加 `--strength 50`，让两路画面各占一半。横屏输出 3840 × 2160，竖屏输出 2160 × 3840，等比适配，必要时补边。

**有变速曲线时先核对版本。** v0.5.0 先用 `interpolate`，在剪辑工具中按曲线选帧，再用 `upscale`。若 `vcut help interpolate` 已列出 `--curve`，可用 v0.7.1 及以上版本先预览再复用 CSV 直出 4K。两步都指定 `--engine anime`，预合成镜头按 1 倍速回填。详见[完整命令与验收方法](skills/jianying-anime-edit/references/tools.zh-CN.md#用-vcut-精修到-4k)。

## 使用示例

把文件名和路径替换成自己的。第一次使用时可以只试剪一小段。

> 用 $jianying-anime-edit 分析参考片，从「素材」目录挑不同角色，先试剪开头 8 秒。保留长短拍，换人时对齐视线和跑步方向。保留原色，给我看无字幕粗剪和切点表，等我确认。

确认粗剪后，再指定需要精修的镜头。

> 用 $jianying-anime-edit 精修已通过的第二版。只处理转身和对话两镜，2D 用 100%，3D 用 70%。先调色，再补帧并按原曲线选帧，最后超分至 4K 并回填原声。保留旧时间线，给我看前后对比和耗时。

已有版本也可以局部返修。

> 用 $jianying-anime-edit 对比两个版本。第二版的运镜更好，第三版的转身更连贯。只改 12 到 16 秒，保留旧稿，检查后面的卡点有没有漂移。

解说模块还提供[底部字幕预检和顶部标注检查](skills/anime-recap/references/delivery.zh-CN.md#字幕复用与顶部安全区)。离线字幕副本不会自动写入剪映。

## 包含哪些工具

| 任务 | 工具与条件 |
| --- | --- |
| 拆分镜头、规划变速与转场 | [Skill 工作流](skills/jianying-anime-edit/SKILL.zh-CN.md) 引导 Codex 观察画面并定位切点。实际分析和导出取决于本机可用的媒体工具。 |
| 查找素材 | [inventory.py](skills/jianying-anime-edit/scripts/inventory.py) 读取文件夹或 CSV、TSV、JSON、JSONL 清单。可映射自定义列名。脚本只查路径和已有标签，角色与动作需要看画面确认。 |
| 校验时间线 | [timeline.py](skills/jianying-anime-edit/scripts/timeline.py) 接收已经确认的帧号，输出切点表，并可检查符合条件的剪映草稿 ZIP 和恒帧率视频。 |
| MV 选帧与卡点 | [shot_curve.py](skills/anime-mv/scripts/shot_curve.py) 导出逐帧来源和 VCut 曲线。可选的无损打包需要支持 libx264 的 FFmpeg 和 ffprobe。 |
| 透明歌名与歌词 | [mv_text.py](skills/anime-mv/scripts/mv_text.py) 输出透明 MOV 图层，需要 Pillow、覆盖所用文字的字体、FFmpeg 和 ffprobe。 |
| 剪映草稿 | 默认通过 VCut 操作剪映工程。本仓库不附带剪映、剪辑引擎或素材库。 |

漫剪脚本使用 Python 3.10+ 标准库，运动分析另需新版 VCut。探测媒体信息和检查成片时间戳时还需 `ffprobe`。仅做下方测试无需准备视频。

## 验证与反馈

在本仓库根目录运行离线测试，覆盖自定义列名、同名文件、缺失素材、分数帧率、切点漂移和资源缺失。

```sh
python3 -m unittest discover -s tests -v
```

欢迎提交 [Issue](https://github.com/siyuan-liu31/animeflow/issues)。反馈剪辑问题时，请给出帧率、时间段、预期效果和实际表现。请用模拟文件名和最小示例，避免上传私人素材、目录清单、账号信息或完整草稿。

## 许可证

代码和 Skill 采用 [MIT](LICENSE)。README 中的静音预览仅获授权用于非商用展示，不在 MIT 授权范围内。请自行准备有权使用的素材。
