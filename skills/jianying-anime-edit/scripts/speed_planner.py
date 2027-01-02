#!/usr/bin/env python3
"""Frame-locked source/target retiming and native draft compiler adapter.
No video rendering, source modification, or registration.
Curve interpolation is piecewise-linear; native playback calibration is separate.
"""
import argparse
import copy
import hashlib
import json
import math
import os
import sys
import uuid
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

PRESETS = {
    "fast-slow": [(0,2.2),(.25,1.65),(.55,.95),(1,.35)],
    "slow-fast": [(0,.35),(.45,.95),(.75,1.65),(1,2.2)],
    "fast-slow-fast": [(0,2.0),(.25,1.1),(.5,.35),(.75,1.1),(1,2.0)],
    "linear": [(0,1),(1,1)]
}
US = Decimal(1000000)
FPS = Decimal(60)

def dec(v):
    d = Decimal(str(v))
    if not d.is_finite():
        raise ValueError("时间必须为有限数")
    return d
def rounded(d):
    return int(d.to_integral_value(rounding=ROUND_HALF_UP))
def micro(v):
    return rounded(dec(v)*US)
def frame(v):
    return rounded(dec(v)*FPS)
def frame_us(f):
    return rounded(Decimal(f)*US/FPS)
def seconds(us):
    return us/1e6

def integral(points, basis, limit=1.0):
    """Integral of speed (target x) or reciprocal speed (source x)."""
    total = 0.0
    for (a,u),(b,v) in zip(points, points[1:]):
        w = min(b,limit)-a
        if w <= 0:
            break
        q = u+(v-u)*w/(b-a)
        if basis == "target":
            total += w*(u+q)/2
        else:
            total += w/u if abs(q-u)<1e-10 else w*math.log(q/u)/(q-u)
        if limit <= b:
            break
    return total

def solve(source_us, target_us, raw, basis):
    if basis not in ("source","target"):
        raise ValueError("curve_basis 必须为 source 或 target")
    pts=[(round(float(x),4),float(y)) for x,y in raw]
    if len(pts)<2 or pts[0][0]!=0 or pts[-1][0]!=1:
        raise ValueError("曲线 x 点必须从0到1")
    if any(not math.isfinite(x) or not math.isfinite(y) or y<=0 for x,y in pts):
        raise ValueError("只允许有限正速度；停帧/倒放须另作原生编辑")
    if any(a[0]>=b[0] for a,b in zip(pts,pts[1:])):
        raise ValueError("曲线 x 必须严格增大（4位精度后也不得重叠）")
    ratio=source_us/target_us
    k=ratio/integral(pts,basis) if basis=="target" else ratio*integral(pts,basis)
    pts=[(x,round(y*k,4)) for x,y in pts]
    if any(y<0.01 or y>100 for x,y in pts):
        raise ValueError("求解速度超出保守范围0.01–100；请修改时长/形状")
    actual=target_us*integral(pts,basis) if basis=="target" else source_us*integral(pts,basis)
    err=actual-(source_us if basis=="target" else target_us)
    if abs(err)>min(500, float(US/FPS)/10):
        raise ValueError(f"剪映4位精度残差过大: {err:.1f}us")
    return pts,err

def sample_source(points,basis,source_us,target_us,t):
    x=max(0.0,min(1.0,t/target_us))
    if basis=="target":
        return target_us*integral(points,basis,x)
    # Invert cumulative output time for source-coordinate speed curves.
    lo,hi=0.,1.
    for _ in range(48):
        mid=(lo+hi)/2
        if source_us*integral(points,"source",mid) < t:
            lo=mid
        else:
            hi=mid
    return source_us*(lo+hi)/2

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def prepare(source_path, compiler_path, report_path, basis):
    src=Path(source_path).resolve(); out=Path(compiler_path).resolve(); report=Path(report_path).resolve()
    if len({src,out,report})!=3 or out.exists() or report.exists():
        raise ValueError("输出必须是两个不同的新文件")
    if out.parent!=src.parent or report.parent!=src.parent:
        raise ValueError("输出 spec 与报告必须和输入 spec 同目录，保留相对素材路径")
    spec=json.loads(src.read_text(encoding="utf-8-sig"))
    if not isinstance(spec,dict) or not isinstance(spec.get("clips"),list) or not spec["clips"]:
        raise ValueError("需要 clips 主视频轨")
    canvas=spec.setdefault("canvas",{})
    if dec(canvas.setdefault("fps",60))!=FPS:
        raise ValueError("本机速度引擎要求60fps可编辑工程")
    data=copy.deepcopy(spec)
    plans=[]; cursor=Decimal(0); previous_end=0
    for i,c in enumerate(data["clips"]):
        raw_start=dec(c.get("start",cursor)); raw_dur=dec(c["duration"])
        if raw_start<cursor or raw_dur<=0:
            raise ValueError(f"clip {i}: 主轨乱序、重叠或非正时长")
        start_f,end_f=frame(raw_start),frame(raw_start+raw_dur)
        start_us,end_us=frame_us(start_f),frame_us(end_f)
        target_us=end_us-start_us
        if target_us<=0 or start_us<previous_end:
            raise ValueError(f"clip {i}: 吸附60fps后不足一帧或重叠")
        source_start=micro(c.get("source_start",0))
        if source_start<0:
            raise ValueError(f"clip {i}: 负源入点")
        source_duration=target_us
        cp=c.pop("speed_plan",None)
        if "curve_speed" in c or ("speed" in c and dec(c["speed"])!=1):
            raise ValueError(f"clip {i}: 不能同时使用未规划 speed/curve_speed；请改用speed_plan")
        c.pop("speed",None)
        info={"index":i,"path":c["path"],"source_start_us":source_start,
              "target_start_us":start_us,"target_duration_us":target_us,
              "target_start_frame":start_f,"target_end_frame":end_f}
        if cp is not None:
            source_duration=micro(cp["source_duration"])
            if source_duration<=0:
                raise ValueError(f"clip {i}: source_duration 必须正数")
            preset=cp.get("preset","fast-slow")
            raw=cp.get("points")
            if raw is None:
                if preset not in PRESETS:
                    raise ValueError(f"clip {i}: 未知曲线预设")
                raw=PRESETS[preset]
            points,err=solve(source_duration,target_us,raw,basis)
            ident=str(uuid.uuid4()).upper()
            label=cp.get("name") or "AnimeFlow "+preset
            c["curve_speed"]={"name":label,"id":ident,"points":points}
            info.update({"curve_basis":basis,"curve_id":ident,"points":points,
                         "mean_speed":source_duration/target_us,
                         "endpoint_residual_us":round(err,3),
                         "mapping_samples":[{"target_offset_us":round(target_us*j/4),
                            "source_offset_us":round(sample_source(points,basis,source_duration,target_us,target_us*j/4))}
                            for j in range(5)]})
            results=[]
            for anchor in cp.get("anchors",[]):
                t=micro(anchor["target_offset"]); s=micro(anchor["source_offset"])
                if not (0<=t<=target_us and 0<=s<=source_duration):
                    raise ValueError(f"clip {i}: 动作锚点超出区间")
                predicted=sample_source(points,basis,source_duration,target_us,t)
                tol=max(0,float(dec(anchor.get("tolerance_frames",1))))*1e6/60
                if abs(predicted-s)>tol:
                    raise ValueError(f"clip {i}: 动作锚点偏差 {round(predicted-s)}us，调整曲线点再求解")
                results.append({"target_offset_us":t,"expected_source_offset_us":s,
                                "predicted_source_offset_us":round(predicted),"error_us":round(predicted-s)})
            info["anchors"]=results
        info["source_duration_us"]=source_duration
        c["start"]=seconds(start_us);c["duration"]=seconds(target_us);c["source_start"]=seconds(source_start)
        if c.get("keyframes"):
            channels=c["keyframes"].values() if isinstance(c["keyframes"],dict) else [ch.get("points",[]) for ch in c["keyframes"]]
            for ch in channels:
                if any(micro(p.get("time",0))>target_us for p in ch):
                    raise ValueError(f"clip {i}: 关键帧超出目标时长")
        plans.append(info);cursor=raw_start+raw_dur;previous_end=end_us
    for i,c in enumerate(data["clips"]):
        tr=c.get("transition")
        if tr and isinstance(tr,dict) and tr.get("duration") is not None:
            if i==len(plans)-1 or micro(tr["duration"])>min(plans[i]["target_duration_us"],plans[i+1]["target_duration_us"]):
                raise ValueError(f"clip {i}: 转场超出相邻目标时长或无右镜头")
    # Keep explicitly specified overall duration and non-video tracks unchanged.
    with out.open("x",encoding="utf-8") as f:
        json.dump(data,f,ensure_ascii=False,indent=2)
    result={"schema":"animeflow.speed.v1","fps":60,"compiler_spec":str(out),
            "spec_sha256":digest(out),"curve_basis":basis,
            "native_calibration":"unverified: source/target basis and linear interpolation require actual editor playback",
            "clips":plans}
    with report.open("x",encoding="utf-8") as f:
        json.dump(result,f,ensure_ascii=False,indent=2)
    return result

def install_plan(plan_path,spec_path):
    """Patch only current-process jy parser/compiler, never its installed files."""
    from jy_cli import draft
    from jy_cli import material as ml
    plan=json.loads(Path(plan_path).read_text(encoding="utf-8-sig"))
    if plan.get("schema")!="animeflow.speed.v1" or plan.get("fps")!=60 or digest(spec_path)!=plan.get("spec_sha256"):
        raise ValueError("速度报告与已规划 spec 哈希不一致或版本不支持")
    plist=plan["clips"]
    if not plist or any(p["index"]!=i for i,p in enumerate(plist)):
        raise ValueError("无效主轨速度报告")
    # Confirm the report hasn't changed since preparation: actual curve points and times must match.
    input_spec=json.loads(Path(spec_path).read_text(encoding="utf-8-sig"))
    for p,c in zip(plist,input_spec["clips"]):
        if (micro(c["start"])!=p["target_start_us"] or micro(c["duration"])!=p["target_duration_us"]
            or micro(c.get("source_start",0))!=p["source_start_us"] or c["path"]!=p["path"]):
            raise ValueError("速度报告和 spec 的源/目标范围不一致")
        if "curve_id" in p:
            pts=c["curve_speed"]["points"]
            if c["curve_speed"]["id"]!=p["curve_id"] or pts!=p["points"]:
                raise ValueError("速度报告和spec曲线不一致")
            actual=p["target_duration_us"]*integral(pts,p["curve_basis"]) if p["curve_basis"]=="target" else p["source_duration_us"]*integral(pts,p["curve_basis"])
            wanted=p["source_duration_us"] if p["curve_basis"]=="target" else p["target_duration_us"]
            if abs(actual-wanted)>500 or abs(p["mean_speed"]-p["source_duration_us"]/p["target_duration_us"])>1e-9:
                raise ValueError("速度报告的积分不闭合")
    if len(plist)!=len(input_spec["clips"]):
        raise ValueError("主轨数量不一致")
    parse0,segment0,curve0=draft._parse_clips,draft._segment,ml.curve_speed_material
    def parse(spec, spec_dir, tool, warnings, media_host=None):
        check=copy.deepcopy(spec)
        if len(check["clips"])!=len(plist):
            raise ValueError("实际编译主轨数量变化")
        # Use a safe short range for upstream source/overlap checks, then prove real range with ffprobe.
        for c,p in zip(check["clips"],plist):
            c["start"]=seconds(p["target_start_us"])
            c["source_start"]=seconds(p["source_start_us"])
            c["duration"]=seconds(min(p["source_duration_us"],p["target_duration_us"]))
        clips=parse0(check,spec_dir,tool,warnings,media_host=media_host)
        for clip,p in zip(clips,plist):
            length=micro(clip["probe"]["duration_s"])
            if p["source_start_us"]+p["source_duration_us"]>length+1:
                raise ValueError(f"clip {p['index']}: 真实源时长不足 {length}us")
            clip["start"]=seconds(p["target_start_us"]);clip["duration"]=seconds(p["target_duration_us"])
            clip["source_start"]=seconds(p["source_start_us"])
        return clips
    count=0
    def segment(mid,start_us,duration_us,*,source_start_us=0,render_index=0):
        nonlocal count
        s=segment0(mid,start_us,duration_us,source_start_us=source_start_us,render_index=render_index)
        if count<len(plist):
            p=plist[count]
            if (render_index,start_us,duration_us,source_start_us)!=(count,p["target_start_us"],p["target_duration_us"],p["source_start_us"]):
                raise ValueError("上游视频片段生成顺序或时间字段与计划不同，停止编译")
            s["source_timerange"]["duration"]=p["source_duration_us"]
            count+=1
        return s
    rates={p["curve_id"]:p["mean_speed"] for p in plist if "curve_id" in p}
    def curve(points,*,name="",preset_id="",speed=None):
        if preset_id not in rates:
            raise ValueError("发现未规划原生速度曲线，停止编译")
        return curve0(points,name=name,preset_id=preset_id,speed=rates[preset_id])
    draft._parse_clips=parse;draft._segment=segment;ml.curve_speed_material=curve
    return plan

def verify(draft_path,plan_path):
    p=Path(draft_path).resolve(); plan=json.loads(Path(plan_path).read_text(encoding="utf-8-sig"))
    d=json.loads((p/"draft_info.json").read_text(encoding="utf-8-sig"))
    tracks=[t for t in d["tracks"] if t["type"]=="video"]
    if len(tracks)!=1 or len(tracks[0]["segments"])!=len(plan["clips"]) or d["fps"]!=60:
        raise ValueError("视频主轨/工程帧率不匹配")
    mats=d["materials"]; speeds={x["id"]:x for x in mats["speeds"]}; videos={x["id"]:x for x in mats["videos"]}
    for s,c in zip(tracks[0]["segments"],plan["clips"]):
        if s["source_timerange"]!={"start":c["source_start_us"],"duration":c["source_duration_us"]}:
            raise ValueError("原生源时间范围不匹配")
        if s["target_timerange"]!={"start":c["target_start_us"],"duration":c["target_duration_us"]}:
            raise ValueError("原生目标时间范围不匹配")
        v=videos[s["material_id"]]
        if c["source_start_us"]+c["source_duration_us"]>v["duration"]+1 or not Path(v["path"]).is_file():
            raise ValueError("源文件引用或长度错误")
        orig=Path(c["path"])
        if not orig.is_absolute():
            orig=Path(plan["compiler_spec"]).parent/orig
        if orig.resolve()!=Path(v["path"]).resolve():
            raise ValueError("草稿没有引用计划中的原始/精修干净素材")
        if "curve_id" in c:
            sm=[speeds[x] for x in s["extra_material_refs"] if x in speeds and speeds[x].get("mode")==1]
            if len(sm)!=1 or sm[0]["curve_speed"]["id"]!=c["curve_id"] or abs(sm[0]["speed"]-c["mean_speed"])>1e-7:
                raise ValueError("原生速度材质丢失或均速错误")
            if [[x["x"],x["y"]] for x in sm[0]["curve_speed"]["speed_points"]]!=c["points"]:
                raise ValueError("原生速度点不匹配")
    return {"status":"structural_pass","clips":len(plan["clips"]),"fps":60,
            "curves":sum("curve_id" in x for x in plan["clips"]),
            "native_playback":"unverified","curve_basis":plan["curve_basis"],
            "note":"结构、积分及时间范围通过；剪映真实插值方式与动作落点需实播校准。"}

def main():
    ap=argparse.ArgumentParser()
    sp=ap.add_subparsers(dest="cmd",required=True)
    q=sp.add_parser("prepare");q.add_argument("--spec",required=True);q.add_argument("--out-spec",required=True);q.add_argument("--plan",required=True)
    q.add_argument("--curve-basis",choices=["target","source"],default="target")
    q=sp.add_parser("verify");q.add_argument("--draft",required=True);q.add_argument("--plan",required=True)
    a=ap.parse_args()
    try:
        if a.cmd=="prepare":
            r=prepare(a.spec,a.out_spec,a.plan,a.curve_basis)
            print(json.dumps({"status":"planned","clips":len(r["clips"]),"curve_basis":r["curve_basis"],"plan":a.plan,"spec":a.out_spec,"native_calibration":r["native_calibration"]},ensure_ascii=False))
        else:
            print(json.dumps(verify(a.draft,a.plan),ensure_ascii=False))
        return 0
    except (ValueError,KeyError,TypeError,OSError,ArithmeticError) as e:
        print(json.dumps({"status":"error","reason":str(e)},ensure_ascii=False))
        return 2

if __name__=="__main__":
    sys.exit(main())
