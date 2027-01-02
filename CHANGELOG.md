# 更新记录

## v0.10.0 · 2027-01-02 · 编辑器选择、MV 字幕与日报授权

- Choose a VCut timeline target for new edits. MV captions default to white and support optional styling. Fixed a fractional frame rate issue in lyric sweeps.
- Check the scheduled job and account against a private local grant before unattended daily publishing.

- 对接 VCut 时间线交付，保留原工程。MV 默认白字，可选雪花样式与扫色，修复 24000/1001 fps 下扫色起帧的除零问题。无人值守日报按本机授权匹配任务与账号，查重后保存回执。分发检查拦截内嵌的私人发布约定。

## v0.9.0 · 2027-01-01 · MV 精修与透明字幕

- 新增 A 字胶片图标，随五个独立技能一起分发。

- MV 支持按原片帧号排除冗余帧、固定动作落点并校验无损选段。新增透明歌名和歌词图层工具、剧情镜头与返修指南。
- 补充解说混音、片名标注、日报配音补救和字幕复核。抖音发布按账号与期日核对回执，避免重复投稿。
- Map approved source frames to VCut curves, verify optional lossless packing and render transparent title or lyric layers. Added guidance for narrative shots and repairs.
- Updated recap mixing, bulletin narration and caption checks. Reuse verified Douyin receipts to prevent duplicate submissions.

## v0.8.0 · 2026-12-25 · 漫剪风格与打击卡点

- 漫剪按指定类型选用唯美卡点流、立体冲击流、情绪剧情流或动态漫画流。立体冲击流涵盖接触帧、文字闪色、前后遮挡和景深运镜。
- 新增单镜曲线工具，校验接触姿态和拍点，导出 VCut 逐帧 CSV。统一末帧精度，报告半帧取样的两种可能落点。
- Choose one of four bilingual editing guides. The new impact curve tool checks contact poses against beats, exports a per-frame VCut CSV and flags half-frame ambiguity.

- 日报定稿和发布资料按期日保存在指定本地目录，配音不触发成片云端归档。
- Save daily exports and publishing materials locally by edition date. Voice generation no longer implies a cloud delivery step.

- 动漫资讯日报可以按授权在验收后直接交给抖音发布。按北京时间查重，当天即发，普通作品保留原排期规则。
- Daily anime news can now pass verified exports to Douyin for authorized same-day posting on completion. Ordinary schedules remain independent.

- 新增独立的抖音发布技能，支持离线排期、双封面、话题、章节与全文总结，按授权提交后核对合集顺序和日期。
- Added a standalone Douyin skill for offline planning, covers, hashtags, chapters, summaries and verification of authorized scheduled posts.

- 漫剪指南补充提前切镜、鼓点回弹和跨帧率换算，区分逐镜复刻与固定提前一帧。
- The editing guides now cover cut timing, rebound speed on drum hits and one-frame leads across frame rates.

## v0.7.0 · 2026-12-21 · English workflows and measured speed ramps

- All four skills now include English instructions, examples and tool recipes alongside the original Chinese guides. Existing skill names and script paths stay stable.
- Added a bilingual timing reference with measured gestures, action matching and a reusable CSV. Try the companion VCut Studio v0.7.1 for pose locking and beat-aligned motion.
- 四套 Skill 保留中文详版，新增英语入口、变速参数与跨人物动作案例，继续以原色粗剪确认后再精修。

## v0.6.0 · 2026-12-20 · 漫剪创意与动效

- 根据情绪和动作设计多种剪法，加入变速、回卷、跨角色接剪和分层排查。单片参数只用于案例参考。
- 对接 VCut v0.7.0 的运动分析与特效规划，增加本地效果复盘、原画核验和曲线迁移工具。保留动漫资讯日报、剧情解说和 MV 模块。
- 修复复盘脚本对 Python 3.10 的兼容性。拒绝越界的镜内落点、无效相机数据和过大的动效文件。四语说明统一原色粗剪、通过后从原片精修的流程。

## v0.5.0 · 2026-12-20 · 动漫资讯日报

- 新增「动漫资讯日报」Skill，涵盖官宣查证、口播与 PV 对镜、字幕与成片验收，以及按日期交付。可单独安装。配音与剪辑工具、目标工程及调度按使用者的环境配置。

## v0.4.0 · 2026-12-20 · 参考调色与风格复用

- 漫剪 Skill 接入 VCut Studio v0.6.0 的参考视频调色与本机风格库。支持指定参考片、命名风格和本机默认项。审片阶段保存选定强度，精修时复用确认的参数。
- 四语 README 补充从安装到预览的命令。新增视觉匹配、候选缓存和保留原色的说明。引擎、权重和个人风格均独立于技能包。

## v0.3.1 · 2026-12-20 · 变速与字幕验收

- 新增 VCut v0.5.2 的逐镜变速示例，说明如何验证并复用 CSV、避免重复变速，以及如何在 v0.5.0 分步选帧。
- 解说模块补充底部字幕预检、顶部标注安全区和逐条验收。可单独安装，不要求额外的私人样式配置。

## v0.3.0 · 2026-12-20

- 漫剪精修改用 VCut Studio v0.5.0 的本地动漫引擎。先在源尺寸用 RIFE 4.26 补帧，按需要选帧，再用 AnimeVideo V3 输出 4K。2D 默认混合 100%，3D 或未指定风格默认 70%。
- 补充[模型复用、直出和分步处理](skills/jianying-anime-edit/references/tools.zh-CN.md#用-vcut-精修到-4k)，说明静音输出、音轨回填、有效尺寸和快速遮挡检查。
- 同步中、英、日、韩四种 README 的安装、升级和使用示例。三个 Skill 仍可独立安装。解说和 MV 的调用方式不变。VCut、模型与推理环境另行安装。

## v0.2.0 · 2026-12-20

- 一个下载包提供漫剪、动漫解说和 MV 三个可独立安装的 Skill。原漫剪调用名 `$jianying-anime-edit` 保持不变。四种语言的 README 已更新下载和安装说明。
- 用 `$anime-recap` 整理剧情、口播和原声落点。新增按片段恒速迁移字幕、核对必留对白和检查字幕时长的脚本。
- 用 `$anime-mv` 将已有录音与画面动作对齐。新增将已确认的毫秒切点转换成恒帧率时间线的工具。
- 三个模块默认通过 VCut 操作剪映。返修时在原工程新建时间线，保留旧版。解说工作流增加备份、分轨核对、防重复及回退说明。继续支持离线核验已有草稿包。
- 增加公开文件清单、预览摘要和常见敏感信息检查。个人工程、素材和偏好保留在本地。

## v0.1.0 · 2026-12-19

- 首次发布可直接解压安装的 `jianying-anime-edit` 技能包，附剪辑参考、素材清单与时间线校验脚本和 SHA-256 校验值。保留原调用命令。
- 四种语言的 README 均提供技能包与安装说明。

## 2026-12-19 · AnimeFlow

- 项目更名为 AnimeFlow，更新四种语言的安装地址、下载链接与反馈入口。已安装的 Skill 仍可用 `$jianying-anime-edit` 调用。

## 2026-12-19 · 多语言 README

- 增加英文、日文、韩文说明，保留中文为默认入口。四个版本共用同一份静音预览，分别链接到 VCut Studio 对应语言的安装与示例页。

## 2026-12-19 · 先审粗剪，再精修

- 粗剪展示滤镜和调色，用户确认后从干净镜头按需补帧、超分。加入重复帧、动作抢拍、放大后发糊和局部双影的处理方法。
- 补充 VCut 安装入口及逐镜返修的验收步骤。

## 2026-12-17 · 首次公开

- 整理参考片拆镜、跨角色动作衔接、相机运动、变速与返修流程。
- 支持从本地目录及 CSV、TSV、JSON、JSONL 清单生成候选素材索引。
- 提供恒帧率切点表、剪映草稿包校验和视频时间戳检查。
