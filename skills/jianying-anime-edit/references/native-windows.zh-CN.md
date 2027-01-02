# Windows 剪映原生草稿可选适配

仅当用户明确选择 Windows 剪映并要求原生可编辑变速/效果时使用；此入口补充现有 VCut、风格、冲击、动作及特效说明，不替代作者原有工作流。依赖另行安装的 MediaCLI `jy` 与剪映专业版，不包含模型和媒体。

## 资源与路径

`scripts/native_jy.py` 默认在当前用户的本地应用数据目录定位 MediaCLI，可通过 `ANIMEFLOW_MEDIACLI`、`JY_JIANYING_CACHE`、`JY_DRAFT_ROOT` 指定实际目录。Windows 本地盘符由本地 ffprobe 检查，不误判为远程 PC 素材；只适配当前进程。生成独立新草稿时直接引用源媒体，不 staging、不登记，不覆盖旧草稿或编辑正在打开/加密的工程。

```powershell
python scripts/native_jy.py resolve text_animation "渐显"
python scripts/native_jy.py resolve transition "叠化" --online
```

在线目录的精确资源身份与实际本地包路径均核对后才返回 ready；这不代表已经在剪映播放或导出验证。查询入口本身不下载。在线查询及获取素材遵循本次授权和会员权限。字段以安装工具 help/USAGE 为准，不猜素材 ID，不替代原有效果与冲击设计说明。

## 原生变速时间计划

当项目确定使用 60fps 可编辑工程时，用 `scripts/speed_planner.py` 明确计算每镜源长和目标长，将累计切点吸附到 60fps 帧网格。源素材按用户指定帧率（例如 120fps）处理和保留，工程帧率与素材帧率分开；不改变其他流程的默认帧率。

新草稿 spec 中，`duration` 是目标时长、`source_start` 是源入点、`speed_plan.source_duration` 是消耗的源时长（秒）。使用先快后慢 fast-slow、先慢后快 slow-fast、fast-slow-fast、linear 或自定义正速度 points（归一化 x 从0到1）。

```json
{"canvas":{"width":1920,"height":1080,"fps":60},"clips":[{"path":"shot.mp4","source_start":0.1,"duration":0.8,"speed_plan":{"source_duration":0.5,"preset":"fast-slow"}}]}
```

```powershell
python scripts/speed_planner.py prepare --spec plan-input.json --out-spec compiled-spec.json --plan speed-plan.json --curve-basis target
python scripts/native_jy.py draft build --spec compiled-spec.json --speed-plan speed-plan.json -o new-draft
python scripts/speed_planner.py verify --draft new-draft --plan speed-plan.json
```

输入、编译 spec 与报告放同目录，输出使用新路径。通过哈希、源/目标区间、积分、速度点、可选动作锚点和真实源文件长度核验后，编译独立原生 source_timerange、target_timerange 与曲线引用。本可选适配器拒绝未经规划的非1倍速/曲线。其他编辑器、已有多时间线工程和停帧倒放继续遵循原有流程。

**校准边界：** target 模式按输出位置积分速度，source 模式按源位置积分速度倒数。两者是明确的分段线性候选约定，尚不能由数学/草稿验证推断剪映真实横轴和插值方式。首次使用某版本时以连续运动或时间标尺短镜做实际播放/导出比对，再确定模式；分别检查切点、动作和音头，不把结构通过当视觉通过。若 Windows 原生导出失败，说明限制，只有用户允许才预合成替代。补帧/超分在干净恒定源时间轴执行，不预先套用相同原生速度曲线，避免重复变速。
