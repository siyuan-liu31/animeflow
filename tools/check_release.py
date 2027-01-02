"""Local, read-only release preflight. Never print matched content or open symlinks."""
import argparse
from hashlib import sha256
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PREVIEW = "docs/showcase/showcase.webp"
DIGEST = "ec91071805591170a51675c589dae47b21f5f3d92959717e1331e8c9004e61b2"
ALLOWED = {
    "docs/brand/animeflow.svg",
    ".gitignore", "LICENSE", "CHANGELOG.md", "README.md", "README.en.md", "README.ja.md",
    "README.ko.md", "README.zh-CN.md", "docs/llm-wiki.md", PREVIEW, "tools/check_release.py",
    "shared/check_delivery.py", "tests/test_motion.py", "tests/test_effect_log.py", "tests/test_edit_skill.py", "tests/test_animeflow.py",
    "tests/test_douyin_publish.py", "tests/test_speed_planner.py",
}
for name, files in {
    "douyin-publish": ["scripts/plan.py"],
    "anime-recap": ["references/delivery.md", "references/story.md", "scripts/retime_subtitles.py"],
    "anime-mv": ["references/continuity.md", "references/finishing.md", "scripts/mv_text.py", "references/generated-story.md", "references/markers.md", "scripts/markers_to_plan.py", "scripts/shot_curve.py"],
    "anime-news-daily": ["references/editorial.md", "references/delivery.md"],
    "jianying-anime-edit": ["references/speed.md", "references/edit.md", "references/tools.md", "scripts/inventory.py",
                           "scripts/timeline.py", "scripts/check_native.py", "scripts/motion.py", "scripts/effect_log.py", "references/effects.md",
                           "scripts/impact_curve.py", "references/impact.md", "references/beauty.md",
                           "references/story.md", "references/manga.md", "references/native-windows.md",
                           "scripts/native_jy.py", "scripts/speed_planner.py"],
}.items():
    ALLOWED.update(f"skills/{name}/{f}" for f in ["SKILL.md", "agents/openai.yaml", *files])

ALLOWED.update({path[:-3] + ".zh-CN.md" for path in ALLOWED
                if path.startswith("skills/") and path.endswith(".md")})

PATTERNS = {
    "local path": r"(?i)(?:/(?:Users|Volumes|home|private/var)/|[a-z]:[\\/]Users[\\/])",
    "private key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "credential": r"(?:gh[pousr]_|github_pat_|sk-)[a-zA-Z0-9_-]{16,}|AKIA[A-Z0-9]{16}",
    "secret value": r"""(?i)(?:api[_-]?key|token|secret|password|authorization|cookie)[\"']?\s*[:=]\s*[\"']?[^\s\"']{8,}""",
    "auth header": r"(?i)\b(?:bearer|basic)\s+[a-z0-9._~+/-]{8,}=*",
    "private link": r"(?i)(?:[?&](?:projectId|access_token|signature|x-amz-signature)=|(?:liblib\.tv|libtv\.com)/canvas)",
}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def inspect(name, data):
    if name == PREVIEW:
        return [] if sha256(data).hexdigest() == DIGEST else ["unreviewed preview"]
    if len(data) > 512 * 1024 or b"\0" in data:
        return ["unexpected binary or large file"]
    try:
        content = data.decode("utf-8")
    except UnicodeError:
        return ["invalid UTF-8"]
    issues = [label for label, pattern in PATTERNS.items() if re.search(pattern, content)]
    if name.startswith("skills/") and name.endswith((".md", ".yaml")) and re.search(
            r"已获(?:得)?长期授权|has standing authorization|用(?:已登录的)?「[^」]+」账号|"
            r"unattended publishing to \S+|signed-in account [`“][^`”]+[`”]", content, re.I):
        issues.append("embedded publishing grant or account")
    return issues


def audit(ref=None):
    if ref:
        oid = git("rev-parse", "--verify", "--end-of-options", ref + "^{tree}").strip().decode()
        entries = git("ls-tree", "-r", "-z", oid).decode().split("\0")
        tree = {path: meta.split() for meta, path in (s.split("\t", 1) for s in entries if s)}
        names = set(tree)
    else:
        names = set(git("ls-files", "-z", "--cached", "--others", "--exclude-standard").decode().split("\0")) - {""}
    if names != ALLOWED:
        raise ValueError(f"Review file list: extra={len(names - ALLOWED)}, missing={len(ALLOWED - names)}")
    failures = []
    for name in sorted(names):
        if ref:
            mode, kind, obj = tree[name]
            if mode not in {"100644", "100755"} or kind != "blob":
                raise ValueError(f"Unsupported entry: {name}")
            data = git("cat-file", "blob", obj)
        else:
            path = ROOT / name
            if path.resolve() != path or not path.is_file():
                raise ValueError(f"Not a regular local file: {name}")
            data = path.read_bytes()
        for reason in inspect(name, data):
            failures.append(f"{name}: {reason}")
    if failures:
        raise ValueError("\n".join(failures))
    print(f"{len(names)} allowed files checked ({'tree' if ref else 'working copy'})")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ref", help="Check the exact Git tree instead of working files")
    try:
        audit(parser.parse_args().ref)
    except (OSError, subprocess.CalledProcessError, ValueError) as exc:
        parser.error(str(exc))
