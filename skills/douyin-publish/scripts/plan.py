"""Offline Douyin slot planner and optional metadata checks. No browser or uploads."""
import argparse
import json
import os
import stat
import sys
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

CST = timezone(timedelta(hours=8))
REQUIRED = {"#二次元", "#动漫推荐", "#充能计划"}


def matches_daily_grant(task, account):
    """Compare observed values locally. Never print or infer the expected account."""
    path = Path.home() / ".config/animeflow/douyin-daily.json"
    try:
        info = path.lstat()
        if not stat.S_ISREG(info.st_mode) or info.st_size > 4096:
            return False
        if os.name == "posix" and (info.st_uid != os.getuid() or info.st_mode & 0o077):
            return False
        grant = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return (bool(task.strip() and account.strip()) and isinstance(grant, dict)
            and grant.get("enabled") is True and grant.get("scope") == "douyin.daily-news"
            and grant.get("task") == task and grant.get("account") == account)


def news_plan(edition, now, state):
    """Check one Beijing edition. Only the caller can verify the live account."""
    if edition != now.date():
        action = "wrong_date"
    elif state == "exists":
        action = "skip"
    elif state == "absent":
        action = "immediate"
    else:
        action = "verify"
    return {"timezone": "UTC+08:00", "edition": edition.isoformat(), "action": action}


def slots(count, now, busy, start, weekdays, weekends, hours, days):
    if count < 1 or hours < 0 or days < 1:
        raise ValueError("Need a positive count and window, and a nonnegative lead time")
    earliest = now + timedelta(hours=hours)
    latest = now + timedelta(days=days)
    result = []
    for offset in range(days + 1):
        day = now.date() + timedelta(days=offset)
        if day in busy or day < start:
            continue
        for clock in weekends if day.weekday() >= 5 else weekdays:
            candidate = datetime.combine(day, clock, tzinfo=CST)
            if earliest <= candidate <= latest:
                result.append(candidate.strftime("%Y-%m-%d %H:%M"))
                break
        if len(result) == count:
            break
    return result


def check_text(value, limit, label):
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise ValueError(f"{label} needs 1–{limit} characters")


def check_post(post):
    if not isinstance(post, dict):
        raise ValueError("Expected an object per post")
    check_text(post.get("title"), 30, "title")
    check_text(post.get("summary"), 200, "summary")
    tags = post.get("tags")
    if (not isinstance(tags, list) or len(tags) != 5
            or not all(isinstance(t, str) and t.startswith("#") and len(t) > 1
                       and t.count("#") == 1 and not any(c.isspace() for c in t) for t in tags)
            or len({t.casefold() for t in tags}) != 5 or not REQUIRED.issubset(tags)):
        raise ValueError("Use five distinct #tags including " + " ".join(sorted(REQUIRED)))
    duration = post.get("duration_seconds")
    chapters = post.get("chapters")
    if type(duration) is not int or duration <= 0 or not isinstance(chapters, list) or not chapters:
        raise ValueError("Expected positive integer duration_seconds and chapters")
    previous = -1
    for i, chapter in enumerate(chapters, 1):
        if not isinstance(chapter, list) or len(chapter) != 3:
            raise ValueError(f"Chapter {i} needs [second, title, description]")
        second, title, description = chapter
        if type(second) is not int or not previous < second < duration or (i == 1 and second != 0):
            raise ValueError(f"Chapter {i} must start at 0 or advance within the video")
        check_text(title, 12, f"chapter {i} title")
        check_text(description, 100, f"chapter {i} description")
        previous = second


def clock(value):
    return datetime.strptime(value, "%H:%M").time()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--count", type=int, help="number of unscheduled videos")
    source.add_argument("--check", type=Path, help="validate default-profile JSON posts and plan in list order")
    source.add_argument("--daily-news", type=date.fromisoformat,
                        help="check a ready bulletin for YYYY-MM-DD (Beijing time)")
    parser.add_argument("--issue-state", choices=("absent", "exists", "unknown"),
                        help="result of your account and edition check, defaults to unknown")
    parser.add_argument("--unattended", action="store_true",
                        help="daily news only, read actual task name and signed-in account on separate stdin lines")
    parser.add_argument("--busy", type=date.fromisoformat, action="append", default=[],
                        help="occupied YYYY-MM-DD, repeat for every occupied day")
    parser.add_argument("--start", type=date.fromisoformat, help="first allowed date, inclusive")
    parser.add_argument("--now", help="offline simulation, YYYY-MM-DD HH:MM in UTC+8")
    parser.add_argument("--weekday", type=clock, action="append", help="HH:MM, repeat in preference order")
    parser.add_argument("--weekend", type=clock, action="append", help="HH:MM, repeat in preference order")
    parser.add_argument("--hours", type=int, help="minimum lead time (default 2 hours)")
    parser.add_argument("--days", type=int, help="maximum scheduling window (default 14)")
    args = parser.parse_args()
    try:
        if args.unattended and (not args.daily_news or args.now is not None):
            parser.error("--unattended requires --daily-news and the real clock")
        count = args.count
        if args.check:
            posts = json.loads(args.check.read_text(encoding="utf-8-sig"))
            if not isinstance(posts, list) or not posts:
                raise ValueError("Expected a nonempty JSON list of posts")
            for i, post in enumerate(posts, 1):
                try:
                    check_post(post)
                except ValueError as exc:
                    raise ValueError(f"Post {i}: {exc}") from exc
            count = len(posts)
        now = (datetime.strptime(args.now, "%Y-%m-%d %H:%M").replace(tzinfo=CST)
               if args.now else datetime.now(CST))
        if args.daily_news:
            if (args.busy or args.start or args.weekday or args.weekend
                    or args.days is not None or args.hours is not None):
                parser.error("Use --issue-state for the daily edition instead of ordinary booking options")
            plan = news_plan(args.daily_news, now, args.issue_state)
            if args.unattended and plan["action"] == "immediate":
                task, account = (sys.stdin.readline().rstrip("\r\n") for _ in range(2))
                if not matches_daily_grant(task, account):
                    plan["action"] = "verify"
            print(json.dumps(plan))
            return 1 if plan["action"] in {"wrong_date", "verify"} else 0
        if args.issue_state is not None:
            parser.error("--issue-state requires --daily-news")
        result = slots(count, now, set(args.busy), args.start or now.date(),
                       args.weekday or [time(12, 50), time(17, 50)],
                       args.weekend or [time(10, 50)], 2 if args.hours is None else args.hours,
                       14 if args.days is None else args.days)
    except (OSError, ValueError, OverflowError) as exc:
        parser.error(str(exc))
    print(json.dumps({"timezone": "UTC+08:00", "proposed": result, "unscheduled": count - len(result)}))
    return 0 if len(result) == count else 1


if __name__ == "__main__":
    raise SystemExit(main())
