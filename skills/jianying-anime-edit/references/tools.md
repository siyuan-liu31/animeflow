# 库存适配与校验

## 适配当前库存

选用已有的素材检索或剪辑软件媒体池，读少量结果确认字段和相对路径基准。若没有检索接口，调用 [inventory.py](../scripts/inventory.py)。脚本只读用户指定的本地目录或清单，导出候选索引。需要 Python 3.10+，仅在使用 `--probe` 时需要 ffprobe。以下从 Skill 根目录运行，`TMP` 指向新建的本地工作目录，不要放在 Skill 中。

```sh
python3 scripts/inventory.py "$MEDIA" --match '转身|回头|turn' --probe -o "$TMP/candidates.jsonl"
python3 scripts/inventory.py "$LIST" --root "$MEDIA" --map path=视频位置 --map subject=主演 --map action=动作说明 -o "$TMP/library.jsonl"
```

- `MEDIA` 为本次素材根目录。可包含多层子目录。名称无语义时去掉 `--match`，从候选的首、中、尾及变化峰值抽帧，做联系表按动作补标。大库先筛选，避免逐个全量解码。
- `LIST` 可为带表头的 CSV、TSV、JSONL 或 JSON 对象数组，支持 `items`、`results`、`clips`、`assets` 包裹。常用中英文字段自动识别，其他列用 `--map` 指定。Windows 盘符与本机不同、库存分散时先按实际根目录分别映射，不能猜同名文件。多库用“库别名 + file_key + 源区间”定位，路径标识不能判断素材内容或角色是否重复。
- `status=ok` 表示路径存在，使用 `--probe` 时还需探测成功。完整清单会标记缺失及越界的条目，`--match` 仅筛选有效路径。入出点原样保留，先分清它们是整集追溯时间还是剪辑文件内偏移。切好的片段从自身零点读。
- 库存不足时优先保留落点和动作阶段，换同方向、相似尺度的其他主体，或用对应的手部、脚步、环境运动接续。若与明确的角色、素材范围或不重复要求冲突，标出缺口，不能暗中放宽约束。

## 用 VCut 精修到 4K

先确认用户已通过当前粗剪，按通过版回取未叠调色、字幕或特效的单镜头。独立做画质测试时使用指定测试片段，另存结果。VCut 只处理传入的视频，不会自动读取剪映速度曲线或回填时间线。

### 安装与复用

1. 已有 [VCut Studio v0.5.0](https://github.com/siyuan-liu31/vcut-studio/releases/tag/v0.5.0) 或支持动漫引擎的后续版本时，先执行下面的检查。仅安装 AnimeFlow 不会安装 VCut、模型或剪映。示例假设 `vcut` 在 PATH 上。从 VCut 解压目录执行时，macOS 和 Linux 可用 `./vcut`，Windows PowerShell 可用 `.\vcut.exe`。
2. 已有模型时复用原目录。默认位置是用户主目录下的 `.local/share/vcut/anime`。自定义时将 `VCUT_ANIME_HOME` 指向含 `anime.pth`、`r426/flownet.pkl` 和 `r426/IFNet_HDv3.py` 的绝对目录。若解释器在别处，另将 `VCUT_ANIME_PYTHON` 设为 Python 可执行文件的绝对路径。
3. 首次安装或检查报缺项时，按 [VCut 分平台安装指南](https://github.com/siyuan-liu31/vcut-studio/blob/v0.5.0/docs/anime.md) 准备 FFmpeg、ffprobe、Python 环境和上游模型文件。离线安装器 `tools/install_anime.py` 位于 **VCut 安装包**。只补齐缺项，再执行检查。不得用旧引擎替代或自行上传素材。

```sh
vcut version
vcut help enhance
vcut deps anime
```

确认帮助中有 `--engine anime`，依赖检查返回 `{"ready":["anime"]}`。先预检单镜头，核对 `plan.Stages`、`Strength`、`ContentWidth`、`ContentHeight` 和 `Frames`。输入使用方形像素、偶数宽高、无旋转的逐行 SDR 视频。输出选择尚不存在的 MP4 路径。

### 直出或分步处理

**只处理一段无需重新选帧的 3D 镜头**时，使用下面两行。第一行只预检。确认静音交付已获授权后，才执行带 `--run` 的第二行。输入带音轨时，两行还需加 `--mute`，保留原声轨供剪辑时回填。

```sh
vcut enhance input.mp4 output.mp4 --engine anime --style 3d
vcut enhance input.mp4 output.mp4 --engine anime --style 3d --run
```

**有变速曲线时**先用 `vcut help interpolate` 查当前版本。先定镜头长度、动作起点、峰值、停顿和切点。保留干净原片，按镜头拆开。流畅素材按曲线直接选帧，2D 动作合并冗余重复帧时保留原时间，不能先把所有素材统一隔帧抽掉。

确认帮助中有 `--curve` 后，可用 VCut 0.5.2 源码版在粗剪通过后按原曲线精修。v0.5.0 安装包请按下方旧版流程操作。示例使用 60 fps，替换为实际时间线帧率。先用第一行预检，确认静音输出后加 `--run`。生成并审看原尺寸预览后，第二行才能读取第一步导出的映射表。保持相同的裁切起点、风格和输出帧率，再预检并按授权加 `--run`。两条命令都从 `input.mp4` 开始。已有合格的原尺寸选帧视频可直接用 `upscale`，不再变速。

```sh
vcut interpolate input.mp4 selected.mp4 --engine anime --style 2d --fps 60 --curve points.csv
vcut enhance input.mp4 output.mp4 --engine anime --style 2d --fps 60 --curve selected.mp4.curve.csv
```

以下 points.csv 需要至少 24 帧的源镜头。共输出 26 帧，输出帧 8 至 11 固定取源帧 12。

```csv
output_frame,source_frame
0,0
8,12
11,12
25,23
```

- 每镜单独使用 UTF-8 两列 CSV，表头 `output_frame,source_frame` 或 `output_frame,source_seconds`。从当前裁切片段起点算，成片帧从 0 严格递增，末点也输出。源位置可重复定格，不倒退。已通过逐帧表完整保留，稀疏控制点按单调曲线插值。原表若用成片全局帧号或整集源帧，先减去各自起点，核对时间基，不能直接照搬。
- 仅在没有已定曲线且允许新选方案时，用 `--curve fast-slow`、`slow-fast` 或 `fast-slow-fast` 配合 `--frames` 固定镜头长度。匀速单独用 `--speed`。同帧率也能变速。不要把自动预设当作按参考片复刻的动作曲线。
- 核对逐帧表、实际视频帧数、动作落点和画面衔接。保留 `.mp4.curve.csv`。变速已合成到视频，剪映里按 1 倍速回填。保留已通过的时间线音轨，另行核对变速后的同步点。需要剪映原生可拖动曲线时另行核验，不能再套一次速度。
- 旧版可分开用 `interpolate`、剪辑工具按曲线选帧、`upscale`。两条 VCut 命令都显式指定 `--engine anime`。不变速只做补帧时目标帧率必须高于输入。

### 输出与强度

- `--style 2d` 默认 100%，`--style 3d` 和省略风格时默认 70%。需要另选比例时，给 `enhance` 或 `upscale` 加 `--strength 50` 等整数值，范围 0 到 100。0 跳过超分模型。
- 一般补至 60 fps，约 23.976 或 29.97 fps 的输入默认补至 60000/1001。组合命令对已有约 60 fps 或更高帧率的输入默认保留帧率。需要另设帧率时在补帧或组合命令中用 `--fps`。高帧率文件内仍可能有重复画面，先看人物动作。硬切分开处理。
- 横屏画布 3840 × 2160，竖屏 2160 × 3840，等比适配，居中补边。752 × 560 的有效画面为 2900 × 2160。640 × 360 经模型原生 4 倍放大到 2560 × 1440 后，还需要 Lanczos 缩放到 4K。已满足目标尺寸时不会再次超分。
- 核对 `result` 和 `metrics`，记录实际推理设备、处理帧数及耗时。`elapsedSeconds` 含启动和加载。预热测试见[三路对照与计时](https://github.com/siyuan-liu31/vcut-studio/tree/v0.5.0/docs/benchmarks/anime-4k)。按原速与慢速复查眼线、发丝、手指和遮挡。出错查看回执中 `work` 目录的 `anime.log`。

## 输出与校验

默认按 VCut 的使用说明操作。本地探测用 `vcut media probe 文件`，找剪映工程用 `vcut project list --query 名称`。仅在唯一匹配或已确认 ID 时选中，并保留工程类型。先用短段核对时间基、关键帧、字幕与路径。创作提交前按 `vcut notice` 告知并核对任务、素材发送及费用授权。状态不明时查询原任务，不重复提交或自动改用 cutcli。明确要求导出时再导出，保留旧版本。

### 同一项目内保留各版时间线

1. 先按剪辑单确认项目和基准时间线。仅首次确认没有项目时新建，使用自带时间线。后续在原项目复制基准时间线并命名，例如 `v02-粗剪返修`、`v03-精修`。精修从通过版复制。记录项目 ID、时间线名称和 ID。重试复用对应版本，写入和导出前复核当前时间线，旧版保持不变。
2. 按时间线引用核对实际使用的媒体，默认不额外补导入或检查左侧素材箱。用「保留在原有位置」时确保引用位置长期有效。保留可辨识的素材名，文件名为随机编号时附人物、入点与文件名对照表。
3. 优先用本地脚本核验目标时间线、各段入出点和引用文件完整性。打包时另验资源。未实测的检查项标待核。
4. 工具无法选定目标时间线时，优先用剪映客户端在同一项目完成。无法确认目标则暂停相应写入，不另开项目、不覆盖旧版、不直接改写客户端加密文件。导出和备份按版本命名。

### 切点与导出校验

将人工确认的恒帧率边界写入本地 JSON。示例 `{"fps":"30000/1001","cuts":[0,18,27,51]}` 含三个区间，末值是总帧数。可单独使用 [timeline.py](../scripts/timeline.py) 输出切点表，或另外核验草稿和视频。

```sh
python3 scripts/timeline.py "$PLAN" --table > "$TMP/segments.tsv"
python3 scripts/timeline.py "$PLAN" --draft "$ZIP" --movie "$EXPORT"
```

- `--draft` 适用于平铺资源、一镜一段主轨的 cutcli 包。对照每段起止微秒，检查媒体文件名是否存在。多条候选轨时加 `--track`，索引从所有轨道的 0 开始。嵌套、转场重叠、外链素材和多段合一按实际结构另验。资源文件名相符不能代替逐项哈希或重新打开验证。
- `--movie` 可重复，适用于每帧一个视频包的恒帧率文件，依赖 ffprobe。检查视频包数量和时间戳间隔。帧率不同的文件按各自时间基建表。对可变帧率、音频首包延迟和剪辑内容另作核对。
- 一起看对照版时按显示方向上下或左右排列，保留两边相同比例和时间原点，避免拉伸或取最短时长掩盖尾部偏移。音频只用本次指定的那一路。若承诺原声流未改动，另比对音频流哈希、首包时间和尾部。
