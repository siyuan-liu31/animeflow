# 已确认的画面边界

只输入已经选定的切点。镜内动作、口型、歌词时间和节拍可另列，保留原始精度。适用于恒帧率成片。

```json
{"fps":"30000/1001","cuts_ms":[0,601,1702,2102]}
```

在本 Skill 目录运行 [markers_to_plan.py](../scripts/markers_to_plan.py)。

```sh
python3 scripts/markers_to_plan.py markers.json plan.json
```

脚本按绝对时间取最近帧，正好半帧时取偶数。结果为 0、18、51、63 帧，末值是片尾排他边界。输入没有零点、逆序、相邻标记落在同帧或目标已存在时会停止。不要自动挪动切点掩盖错误。若已经有准确的成片帧号，直接保留帧号。

完整仓库可从根目录运行下列命令。第一条输出切点表，第二条核对导出帧数与时间戳。它们不能代替对动作落点的观看。
```sh
python3 skills/jianying-anime-edit/scripts/timeline.py plan.json --table
python3 skills/jianying-anime-edit/scripts/timeline.py plan.json --movie review.mp4
```
