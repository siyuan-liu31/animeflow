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

## 输出与校验

用本机 `cutcli --help` 确认命令，核对 `cutcli draft list` 的结果。多版本并存时先确认目标软件的草稿根目录，必要时仅对当前命令设置 `CUT_DRAFTS_DIR`。建立新版本，先用短段验证实际时间基、关键帧、字幕与路径，完成后查 `cutcli draft info` 并按需求用 `cutcli draft zip` 打包。不要把生成的 ZIP 回写到项目源码目录。

将人工确认的恒帧率边界写入本地 JSON。示例 `{"fps":"30000/1001","cuts":[0,18,27,51]}` 含三个区间，末值是总帧数。可单独使用 [timeline.py](../scripts/timeline.py) 输出切点表，或另外核验草稿和视频。

```sh
python3 scripts/timeline.py "$PLAN" --table > "$TMP/segments.tsv"
python3 scripts/timeline.py "$PLAN" --draft "$ZIP" --movie "$EXPORT"
```

- `--draft` 适用于平铺资源、一镜一段主轨的 cutcli 包。对照每段起止微秒，检查媒体文件名是否存在。多条候选轨时加 `--track`，索引从所有轨道的 0 开始。嵌套、转场重叠、外链素材和多段合一按实际结构另验。资源文件名相符不能代替逐项哈希或重新打开验证。
- `--movie` 可重复，适用于每帧一个视频包的恒帧率文件，依赖 ffprobe。检查视频包数量和时间戳间隔。帧率不同的文件按各自时间基建表。对可变帧率、音频首包延迟和剪辑内容另作核对。
- 一起看对照版时按显示方向上下或左右排列，保留两边相同比例和时间原点，避免拉伸或取最短时长掩盖尾部偏移。音频只用本次指定的那一路。若承诺原声流未改动，另比对音频流哈希、首包时间和尾部。
