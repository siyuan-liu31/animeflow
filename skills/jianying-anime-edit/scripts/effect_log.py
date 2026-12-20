"""A local, append-only notebook for effect trials. No media or remote services."""

import argparse
import datetime
import hashlib
import json
import os
import re
from pathlib import Path


def home():
    return Path(
        os.environ.get(
            "ANIMEFLOW_EFFECTS_HOME", Path.home() / ".local/share/animeflow/effects"
        )
    )


def record(root, item):
    for key in ("effect", "scene", "version", "issue", "change", "evidence", "tool"):
        if (
            not isinstance(item.get(key), str)
            or not item[key].strip()
            or len(item[key]) > 600
        ):
            raise ValueError(f"请核对 {key}")
    if not re.fullmatch("[a-z][a-z0-9-]{0,47}", item["effect"]):
        raise ValueError("请用效果 ID")
    if item["status"] not in ("observed", "tested", "approved", "rejected"):
        raise ValueError("无效结论")
    if (
        item["status"] in ("approved", "rejected")
        and not item.get("feedback", "").strip()
    ):
        raise ValueError("用户结论必须有反馈依据")
    a, b = map(int, item["frames"].split(":"))
    if not 0 <= a < b:
        raise ValueError("需要左闭右开帧区间")
    data = json.dumps(item, ensure_ascii=False, sort_keys=True).encode()
    uid = hashlib.sha256(data).hexdigest()[:24]
    root.mkdir(parents=True, exist_ok=True, mode=0o700)
    path = root / (uid + ".json")
    row = dict(item, id=uid, recorded=datetime.datetime.now(datetime.timezone.utc).isoformat())
    try:
        with path.open("x", encoding="utf-8") as f:
            json.dump(row, f, ensure_ascii=False, indent=2)
    except FileExistsError:
        old = json.loads(path.read_text(encoding="utf-8"))
        if not all(old.get(k) == v for k, v in item.items()):
            raise ValueError("记录冲突，请核对历史")
        return old
    return row


def recent(root, effect=None, scene=None, limit=8):
    rows = []
    for path in root.glob("*.json"):
        if path.is_symlink() or not re.fullmatch("[a-f0-9]{24}", path.stem):
            continue
        r = json.loads(path.read_text(encoding="utf-8"))
        if effect and r["effect"] != effect or scene and r["scene"] != scene:
            continue
        rows.append(r)
    return sorted(rows, key=lambda r: r["recorded"], reverse=True)[:limit]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, default=home())
    sub = ap.add_subparsers(dest="cmd", required=True)
    add = sub.add_parser("add")
    for k in [
        "effect",
        "scene",
        "version",
        "frames",
        "issue",
        "change",
        "tool",
        "evidence",
        "status",
        "feedback",
    ]:
        add.add_argument("--" + k, required=k != "feedback", default="")
    show = sub.add_parser("show")
    show.add_argument("--effect")
    show.add_argument("--scene")
    show.add_argument("--limit", type=int, default=8)
    args = vars(ap.parse_args())
    root, cmd = args.pop("root"), args.pop("cmd")
    try:
        value = record(root, args) if cmd == "add" else recent(root, **args)
    except (ValueError, OSError) as e:
        ap.error(str(e))
    print(json.dumps(value, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
