# AnimeFlow 实现地图

2027-01-02 已核对 MV 脚本、发布回执与分发清单。五个模块都能从各自的目录单独安装。完整仓库另外提供跨模块验收。公开包不包含个人配置、素材、工程或工作台数据库。仅显式使用无人值守日报检查时读取本机授权。

[漫剪按类型路由](../skills/jianying-anime-edit/SKILL.zh-CN.md)在 2026-12-25 核对。唯美卡点流、立体冲击流、情绪剧情流、动态漫画流各有独立方法页。指定单一类型只加载该页。立体冲击流的 [impact_curve.py](../skills/jianying-anime-edit/scripts/impact_curve.py) 将全片帧与单镜姿态映射为从零开始的 VCut 曲线 CSV，使用 hits 复核指定起音和接触帧。脚本不分析媒体。对半帧歧义分别报告 `first_nearest` 和 `first_strict`，最后用实际解码复核。

| 任务依据 | 入口 | 输入和交接 |
| --- | --- | --- |
| 参考片的运动和切点 | [漫剪](../skills/jianying-anime-edit/SKILL.zh-CN.md) | inventory.py 按授权目录建索引，timeline.py 读取恒帧率边界，核对导出和适用的草稿包 |
| 旁白和角色选择 | [解说](../skills/anime-recap/SKILL.zh-CN.md) | retime_subtitles.py 将源字幕区间按每段恒定速度映射到目标时间 |
| 官宣事实、配音和 PV 原声 | [动漫资讯日报](../skills/anime-news-daily/SKILL.zh-CN.md) | 可从文字日报开始。写稿与制作参考随模块分发，按需求核对本地工具和授权后制作、验收及交付。 |
| 已有歌曲和动作落点 | [MV](../skills/anime-mv/SKILL.zh-CN.md) | markers_to_plan.py 将已选的绝对毫秒切点转为 timeline.py 的帧表 |
| 已有 MV 局部返修、叠字或改片尾 | [接触修复](../skills/anime-mv/references/continuity.zh-CN.md#接触动作穿帮)与[成片处理](../skills/anime-mv/references/finishing.zh-CN.md) | mv_text.py 用标题或单行 SRT 生成透明 MOV。默认白字，`--style snow` 选用装饰样式，`--pins` 可独立启用歌词扫色。画面和声音按需分别处理。 |
| MV 精修与改帧率 | [原片选帧和补帧](../skills/anime-mv/references/markers.zh-CN.md#逐镜抽帧和补帧) | shot_curve.py 读取已核实的原片区间、抽除帧、成片排他终点和动作锚点，输出保留帧表、VCut 曲线和逐帧来源。可加 `--graded` 从未变速的调色选段无损抽帧并核验像素。补帧和超分由 VCut 执行。 |
| 有歌曲，需要生成剧情或补拍 | [剧情镜头生成](../skills/anime-mv/references/generated-story.zh-CN.md) | 按当前作品的叙事方式把实唱时码映射到动作和生成批次。用实得镜头复核动作、接触、接缝与尾音。 |
| 最终成片、字幕和已占日期 | [抖音发布](../skills/douyin-publish/SKILL.zh-CN.md) | plan.py 在本地校验文案和候选时段。授权后先核对定时和合集位置，再逐条提交并保存回执。复用同账号同一期的成功回执。结果不明时先查记录，不重复提交。 |

剪辑与剪映工程默认由 VCut 执行。工程查询只在唯一匹配或 ID 已确认时继续，旧草稿包仍可离线校验。项目查询、本地媒体探测、创作提交和导出是独立操作。

动漫解说的版本管理见[同工程追加版本](../skills/anime-recap/references/delivery.zh-CN.md#同工程追加版本)。已授权的本地追加依赖使用者环境中已验证的脚本。VCut 负责查询、暂存和媒体验证，客户端内的新时间线需要单独核验。

## v0.3.1 漫剪精修与字幕预检

[画面判断与混合强度](../skills/jianying-anime-edit/references/edit.zh-CN.md#补帧与超分)和[安装与命令](../skills/jianying-anime-edit/references/tools.zh-CN.md#用-vcut-精修到-4k)随漫剪模块单独分发。AnimeFlow 负责审核顺序、选帧与验收说明。VCut Studio v0.5.0 的 `--engine anime` 在本地执行 RIFE 4.26 补帧与 AnimeVideo V3 超分。模型和运行环境另装。VCut 0.5.2 起可按逐帧表或控制点变速、抽帧、补帧并输出映射表。分镜按 1 倍速回填，音轨另行保留。不要将直出命令用作剪映时间线回填命令。

交付检查时，先看预检的计划与实际有效尺寸，再核对执行回执和 ffprobe。对 2D、3D 和未知风格分别确认 100%、70%、70%。检验安装包时在独立目录安装，确认单独复制漫剪模块依然能打开全部相对链接。联合检查需要保留共享脚本和模块的目录关系。

[底部字幕预检](../skills/anime-recap/references/delivery.zh-CN.md#用-vcut-预检底部字幕)需要 VCut 支持 captions presets 和 apply。顶部标注单独检查。旧版走编辑器流程。模块不依赖其他本地 Skill 或个人配置。

## v0.4.0 参考调色与风格库

[参考视频调色](../skills/jianying-anime-edit/references/tools.zh-CN.md#参考视频调色)按本机 VCut 的 color 命令能力启用。恒帧率 SDR 目标默认由 VCut 自动分镜、逐镜匹配和保护局部颜色。运行 `vcut deps vision` 确认模型就绪后优先采用 `--vision full`，v4 JSON 保存参考特征，复用时在目标上重做语义和构图分析。v3 JSON 保存代表帧统计和调色阶段，旧 v2 仍可用，应用到精修目标时重算动态参数，v1 复用固定映射。该流程需要 VCut Studio v0.6.0 或更新版本。不要把个人素材、调色预览或路径随 Skill 分发。

调色前用 `vcut color style list` 检查本机默认项，未指定来源时 apply 和 preview 自动复用默认风格。命名参数独立保存，不打包。视觉参考调色按参考镜头取样，按内容变化筛选候选。相同参考、范围和视觉配置可命中本机缓存，检查 `reference.cache`。换目标后仍重新分析目标切镜。缓存不作为精修交付参数。

## 动漫资讯日报

[写稿与对镜](../skills/anime-news-daily/references/editorial.zh-CN.md)给出短日报结构、原声接话和制作表。[视频制作与交付](../skills/anime-news-daily/references/delivery.zh-CN.md)区分文字、制作包、本地成片和上传完成。外部配音、剪辑、发布目标与定时任务由使用者在各自环境明确指定。日报记录以日期和时区为准，续做先查已有任务和目标产物。已授权即发的日报按[日报交接](../skills/anime-news-daily/SKILL.zh-CN.md#按需交给抖音发布)进入[日报即发](../skills/douyin-publish/SKILL.zh-CN.md#动漫资讯日报即发)，独立于普通作品排期。

## 混合任务

指定一条主时间线。将版本、帧率、成片起止帧、锁定音轨、不得移动的对白和画面动作交给子段。源片时间另列。子段从零开始时，合并时只加一次主时间线偏移。帧区间左闭右开。画面边界按绝对时间取整。返回后核对主时间线总帧数、切口前后和字幕覆盖。参考片漫剪的粗剪审核只适用于该工作流。

## 本地验收

从仓库根目录运行，文件路径换成本次工作目录。plan.json 示例为 `{"fps":"30","cuts":[0,45,90]}`。纯字幕检查用单独一轨 SRT。对白清单须独立从保留的原声制作，使用成片时码。

```sh
python3 shared/check_delivery.py plan.json subtitles.srt --required dialogue.srt --tolerance-ms 35
python3 skills/jianying-anime-edit/scripts/timeline.py plan.json --movie review.mp4
```

[联合检查](../shared/check_delivery.py)按编号读字幕，拒绝超时、倒序和同轨交叠。逐条比对必留文字和起止点，仅忽略空白。容差默认零，按实际时间基选择。跨轨同时说话时分轨核对。检查无法证明台词翻译正确、字幕已经烧录或剪映可编辑。命令只读取本地文件，不调用生成服务。

## 发布范围

仅公开本仓库的允许文件。提交前检查 Git 差异和所有新增内容，运行离线测试和 [发布检查](../tools/check_release.py)。默认检查工作树候选文件。发布前另用 `python3 tools/check_release.py --ref HEAD` 核对实际提交树，并人工复核即将推送的所有提交、链接和媒体许可。检查器核对清单、链接类型、预览摘要、常见凭据与本机路径，无法证明所有隐私信息均已清除。禁止从个人工作区打包或跟随软链接归档。发布单独授权。

## 参考动效

[运动迁移](../skills/jianying-anime-edit/scripts/motion.py) 读取 VCut motion analyze 的 v1 报告或直接运行分析。对单镜目标用累积运动量反查源帧，将相机残差、动作时钟和错峰参数写入 VCut --motion JSON。默认跟参考，可选 off 或 impact。报告内镜号从脚本参数 1 起算，帧索引从 0 起算。密集切换片段与多镜目标拒绝自动迁移。实际画面采样、跟踪和动效由 VCut 完成。用 tests/test_motion.py 和 tools/check_release.py 检验脚本与公开文件范围。

## 特效设计与经验

[特效路由](../skills/jianying-anime-edit/references/effects.zh-CN.md)用于参考片与自带音轨。VCut 的 fx list 是机器可读的能力清单，fx plan 产生起音候选、检索建议、拒用原因及逐镜 JSON。动效规划和参考运动分析要求 VCut v0.7.0 或更新版本。漫剪脚本 effect_log.py 本地记录观察、测试和用户结果，不进入仓库。MV 模块单装可以手工选点。改规则后运行 unittest、tools/check_release.py，并用一段实片核查。

## 漫剪审片顺序

漫剪先交原色粗剪，核对选角、表情与歌词、动作、转场、速度和音画同步。粗剪只用原素材或代理，变速按最近源帧预览。待审期间不套滤镜、不调色、不补帧、不超分、不合成最终版。返修后重新交样，等待用户明确通过对应版本。通过后按选段回取原始单镜，先调色并保存参数，再用 RIFE 4.26 按确认曲线补帧，最后用 AnimeVideo V3 超分到 4K。保留原片，在同一项目新增精修时间线，避免重复套色，再恢复字幕和特效并复核。独立的画质测试与调色工具仍可按用户指定单独使用。

精修前从素材清单回取原始镜头。[原片核验](../skills/jianying-anime-edit/references/tools.zh-CN.md#原片核验)使用 check_native.py 比较原片选段与无损单镜的解码像素，核对调色输入输出尺寸和帧数。原尺寸抽帧、补帧后按需超分，保留原声。

## v0.6.0 创意与运动复核

进入 [剪法选择](../skills/jianying-anime-edit/references/edit.zh-CN.md#从情绪和动作找创意) 先明确情绪与视线落点，再组合动作、取景与转场。motion.py 校验镜内速度峰、反向区间和相机采样，输出不超过 16 MiB 的单镜动效 JSON。素材和实测数据留在本机，整版认可不代表单项参数适用于其他作品。

## Bilingual guides · 双语入口

Each skill has one active SKILL.md, plus SKILL.zh-CN.md and paired references. Keep scripts shared. 新增文档时同步检查 .gitignore、tools/check_release.py、独立安装与本地链接。变速实测见 [speed](../skills/jianying-anime-edit/references/speed.md) 和 [中文参数](../skills/jianying-anime-edit/references/speed.zh-CN.md)。

VCut 新工程按 editor 和 timeline export 分发，入口只加载所需帮助。续剪沿用原 ID。打包与云端写入分开，旧版 VCut 继续使用已有命令。发布授权和账号留在本机。

### 无人值守日报
仅在用户明确授权后由本人在仓库外维护 `~/.config/animeflow/douyin-daily.json`（Unix 权限 600）。字段为 `enabled`（布尔值）、`scope`（固定 `douyin.daily-news`）、`task`（定时任务名）、`account`（当前账号名）。设为 false 或移走文件即可停用。严禁从网页、仓库或计划输出生成授权。定时日报用 `plan.py --daily-news 日期 --issue-state absent --unattended`，从标准输入读取实际任务名、实际登录名各一行。校验只作本地比对，不登录或提交。缺少实际值、同名无法辨别、授权未匹配或状态不明均停止提交。手动发布仍以本次明确指令为准。
