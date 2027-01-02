"""Local Windows adapter for installed jy CLI; does not change MediaCLI or Jianying."""
import os
from pathlib import Path
import sys
import json

def fail(message):
    print(json.dumps({"schema":"jy.v1","ok":False,"outcome":"unknown","data":None,
                      "error":{"code":"VALIDATION","message":message,"retriable":False}},
                     ensure_ascii=False))
    return 2


def resolve_material(args, base):
    """Resolve one exact material name/ID without inventing a path or downloading."""
    import argparse
    import subprocess
    ap = argparse.ArgumentParser(prog="native_jy.py resolve")
    ap.add_argument("kind", choices=["transition","filter","video_effect","text_effect","text_animation","text_template","video_mask"])
    ap.add_argument("name")
    ap.add_argument("--online", action="store_true", help="query live Jianying catalogue if local cache is insufficient")
    a = ap.parse_args(args)
    def query(*parts):
        try:
            r = subprocess.run([sys.executable, "-B", "-X", "utf8", str(Path(__file__).resolve()), *parts],
                               capture_output=True, encoding="utf-8", errors="replace", timeout=35)
            return json.loads(r.stdout)
        except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
            return {"ok": False, "error": {"message": str(exc)}}
    def exact(result):
        return [x for x in ((result.get("data") or {}).get("items") or [])
                if x.get("kind")==a.kind and a.name in (str(x.get("name")), str(x.get("resource_id")))]
    def emit(data):
        print(json.dumps(data, ensure_ascii=False))
        return 0 if data.get("status")=="ready" else 2
    local = query("effects","cached","--kind",a.kind,"--search",a.name,"--limit","10")
    hits = exact(local)
    if len(hits)==1:
        item=hits[0]
        spec=item.get("spec") or {}
        material=next(iter(spec.values()), {}) if isinstance(spec,dict) else {}
        path=material.get("path") if isinstance(material,dict) else None
        if path and Path(path).is_dir():
            return emit({"status":"ready","evidence":"named_local_cache","material":item})
    if not a.online:
        return emit({"status":"unresolved","reason":"本地没有唯一、路径可核实的精确匹配；必要时使用 --online", "candidates":hits})
    remote=query("effects","search-remote",a.name,"--kind",a.kind,"--limit","10")
    hits=exact(remote)
    if len(hits)!=1:
        return emit({"status":"unresolved","reason":"在线目录没有唯一精确匹配", "candidates":hits,
                     "error":remote.get("error")})
    item=hits[0]
    rid=str(item.get("resource_id") or "")
    cache=Path(os.environ["JY_JIANYING_CACHE"])
    paths=[]
    if rid.isdigit():
        for folder in ("effect","artistEffect"):
            parent=cache/folder/rid
            if parent.is_dir():
                paths.extend(str(p) for p in parent.iterdir() if p.is_dir() and (p/"config.json").is_file())
    if len(paths)==1:
        # Live identity verified by the catalogue, actual package verified on disk.
        match={k:item.get(k) for k in ("kind","name","resource_id","vip","status","source")}
        match["path"]=paths[0]
        return emit({"status":"ready","evidence":"live_catalog_and_actual_local_package","material":match,
                     "note":"按已安装 USAGE.md 对应字段使用 resource_id/path/name；不代表原生出片已验收"})
    return emit({"status":"unresolved","material":item,"paths":paths,
                 "reason":"本机未找到唯一实际缓存包；需按授权取免费素材、重新检索或使用经确认的原生替代。"})

def main():
    args = sys.argv[1:]
    base = Path(os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData" / "Local")))
    cli = Path(os.environ.get("ANIMEFLOW_MEDIACLI", str(base / "Programs" / "MediaCLI")))
    repo = cli / "jianying"
    if not (repo / "jy_cli" / "cli.py").is_file():
        return fail("未找到本机 MediaCLI/jianying。检查 ANIMEFLOW_MEDIACLI。")
    os.environ["PATH"] = str(cli) + os.pathsep + os.environ.get("PATH", "")
    user_data = base / "JianyingPro" / "User Data"
    os.environ.setdefault("JY_JIANYING_CACHE", str(user_data / "Cache"))
    os.environ.setdefault("JY_DRAFT_ROOT", str(user_data / "Projects" / "com.lveditor.draft"))
    if args[:1] == ["resolve"]:
        return resolve_material(args[1:], base)
    # Only the local draft compiler changes path semantics. Never patch installed source.
    local_build = args[:2] == ["draft", "build"] and not any(x in args for x in ("-h","--help"))
    timing_plan = None
    if "--speed-plan" in args:
        at = args.index("--speed-plan")
        if not local_build or at+1 >= len(args) or args.count("--speed-plan") != 1:
            return fail("--speed-plan 仅供本地 draft build 使用，需指定报告路径。")
        timing_plan = args[at+1]
        del args[at:at+2]
    spec_file = None
    if local_build:
        for i, a in enumerate(args):
            if a == "--spec" and i+1<len(args):
                spec_file=args[i+1]
            elif a.startswith("--spec="):
                spec_file=a.split("=",1)[1]
        if spec_file and Path(spec_file).is_file():
            try:
                doc=json.loads(Path(spec_file).read_text(encoding="utf-8-sig"))
                has_curves=any("curve_speed" in c or "speed_plan" in c or ("speed" in c and c.get("speed") not in (1,1.0,"1","1.0"))
                               for c in doc.get("clips",[]))
                if has_curves and not timing_plan:
                    return fail("含变速的草稿须先用 speed_planner.py prepare 计算，再传 --speed-plan 报告。")
            except (ValueError,TypeError) as exc:
                return fail("spec 无法解析: "+str(exc))
        if any(x == "--media-host" or x.startswith("--media-host=") or x == "--force"
               for x in args):
            return fail("此入口仅编译本地独立草稿；不使用远程或强制覆盖。")
        out = None
        for i, a in enumerate(args):
            if a in ("-o", "--output") and i+1 < len(args):
                out = args[i+1]
            elif a.startswith("--output="):
                out = a.split("=",1)[1]
        if not out:
            return fail("请指定独立输出目录 -o PATH。")
        outpath = Path(out).expanduser().resolve()
        live = Path(os.environ["JY_DRAFT_ROOT"]).expanduser().resolve()
        if outpath == live or live in outpath.parents or outpath in live.parents or outpath.exists():
            return fail("输出必须是剪映工程目录以外、尚不存在的新草稿目录。")
        for flag in ("--no-register", "--no-staging"):
            if flag not in args:
                args.append(flag)
    sys.path.insert(0, str(repo))
    from jy_cli import ffmpeg
    if local_build and os.name == "nt":
        # Upstream assumes DRIVE:\\ absolute paths are remote PC paths even on Windows.
        # The local resolver still requires actual existing files and probes each with ffprobe.
        original = ffmpeg.is_windows_path
        def local_windows_path(value):
            p = Path(str(value))
            if p.is_absolute() and p.drive:
                return False
            return original(value)
        ffmpeg.is_windows_path = local_windows_path
    if local_build and timing_plan:
        if not spec_file:
            return fail("需要明确 --spec 路径。")
        try:
            from speed_planner import install_plan
            install_plan(timing_plan,spec_file)
        except (ValueError,OSError,KeyError,TypeError,ImportError) as exc:
            return fail("变速计划校验失败: "+str(exc))
    from jy_cli.cli import main as jy_main
    return jy_main(args)

if __name__ == "__main__":
    sys.exit(main())
