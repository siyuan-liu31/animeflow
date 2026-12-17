"""Read a media folder or manifest without changing the library. Python 3.10+."""
import argparse, csv, hashlib, json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path, PureWindowsPath

EXT = set("mp4 mov m4v mkv webm avi ts mts m2ts mpg mpeg mxf flv wmv 3gp gif webp jpg jpeg png avif tif tiff heic bmp".split())
KEYS = {
    "path": "path file filepath filename relative_path video_path 文件相对路径 相对路径 文件路径 路径 文件名",
    "subject": "subject person character role 人物或主体 人物 角色 主体",
    "action": "action motion 动作 动作分类",
    "tags": "tags labels keywords 画面标签 标签 关键词",
    "source": "show title series 番剧 作品 来源",
    "id": "id clip_id asset_id 素材编号 编号",
    "in": "in start start_time 入点", "out": "out end end_time 出点（不含） 出点"
}

def manifest(path):
    ext = path.suffix.lower()
    with path.open(encoding="utf-8-sig", newline="") as f:
        if ext in (".csv", ".tsv"):
            yield from csv.DictReader(f, delimiter="\t" if ext == ".tsv" else ",")
        elif ext == ".jsonl":
            for line in f:
                if line.strip():
                    yield json.loads(line)
        elif ext == ".json":
            obj = json.load(f)
            if isinstance(obj, dict):
                obj = next((obj[k] for k in ("results","items","clips","assets") if isinstance(obj.get(k),list)),None)
            if not isinstance(obj, list):
                raise ValueError("Expected an array or a results/items/clips/assets array")
            yield from obj
        else:
            raise ValueError("Expected a directory or CSV/TSV/JSON/JSONL")

def index(source, root, mapping, extra):
    if source.is_dir():
        rows = ({"path": p.relative_to(source).as_posix()} for p in sorted(source.rglob("*"))
                if p.suffix.lower().lstrip(".") in EXT | extra and p.is_file())
    else:
        rows = manifest(source)
    for number, row in enumerate(rows, 1):
        if not isinstance(row,dict):
            raise ValueError(f"Record {number} is not an object")
        lookup = {str(k).strip().casefold():v for k,v in row.items()}
        def get(field):
            names = [mapping[field]] if field in mapping else KEYS[field].split()
            for key in names:
                value = lookup.get(key.casefold())
                if value is not None and str(value).strip():
                    return ", ".join(map(str,value)) if isinstance(value,list) else str(value).strip()
            return ""
        name = get("path")
        meta = {k:get(k) for k in KEYS if k!="path"}
        item = dict(record=number, **meta)
        try:
            if not name:
                raise ValueError("missing path field")
            if PureWindowsPath(name).drive and not Path(name).is_absolute():
                raise ValueError("foreign drive; map paths to this library first")
            rel = Path(name.replace(chr(92),"/"))
            p = (root/rel).resolve()
            if not p.is_relative_to(root):
                raise ValueError("outside selected root")
            local = rel.as_posix() if not rel.is_absolute() and ".." not in rel.parts else p.relative_to(root).as_posix()
            item.update(path=local, hint=Path(local).stem,
                        file_key=hashlib.sha256(p.relative_to(root).as_posix().encode()).hexdigest()[:20])
            if not p.is_file():
                raise ValueError("file not found")
            item["status"]="ok"
        except (ValueError, OSError, RuntimeError) as exc:
            item.update(status="unresolved",reason=str(exc))
        yield item

def probe(item,root):
    if item["status"]!="ok":
        return item
    try:
        res=subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries",
            "stream=width,height,avg_frame_rate,duration:format=duration","-of","json",str(root/item["path"])],
            capture_output=True, check=True, timeout=30)
        data=json.loads(res.stdout)
        s=data["streams"][0]
        item["media"]={**s,"duration":s.get("duration",data.get("format",{}).get("duration"))}
    except (OSError,ValueError,IndexError,KeyError,subprocess.SubprocessError) as exc:
        item.update(status="probe_error",reason=type(exc).__name__)
    return item

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source",type=Path)
    ap.add_argument("--root",type=Path,help="Media base for a manifest; default is its parent")
    ap.add_argument("--map",action="append",default=[],metavar="FIELD=COLUMN",help=", ".join(KEYS))
    ap.add_argument("--ext",action="append",default=[],help="Extra folder extension")
    ap.add_argument("--probe",action="store_true",help="Read dimensions, FPS and duration with ffprobe")
    ap.add_argument("--match",help="Regex on valid rows before probing, case insensitive")
    ap.add_argument("-o","--output",required=True,type=Path)
    a=ap.parse_args()
    src=a.source.resolve(strict=True)
    if src.is_dir() and (a.root or a.map):
        ap.error("--root and --map apply to manifests")
    root=(src if src.is_dir() else a.root or src.parent).resolve(strict=True)
    if not root.is_dir():
        ap.error("root must be a folder")
    mapping={}
    for kv in a.map:
        k,_,v=kv.partition("=")
        if k not in KEYS or not v:
            ap.error("Use --map FIELD=COLUMN")
        mapping[k]=v
    items=list(index(src,root,mapping,{s.lower().lstrip(".") for s in a.ext}))
    if a.match:
        rx=re.compile(a.match,re.I)
        items=[x for x in items if x["status"]=="ok" and rx.search(" ".join(x.get(k,"") for k in KEYS))]
    if a.probe:
        with ThreadPoolExecutor(4) as pool:
            items=list(pool.map(lambda x:probe(x,root),items))
    good=sum(x["status"]=="ok" for x in items)
    with a.output.open("x",encoding="utf-8") as f:
        for x in items:
            print(json.dumps(x,ensure_ascii=False),file=f)
    print(f"records={len(items)} usable={good} issues={len(items)-good}",file=sys.stderr)
    if not good:
        raise SystemExit(2)
if __name__=="__main__":
    main()
