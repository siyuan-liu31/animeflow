---
name: douyin-publish
description: Prepare, upload, schedule or verify finished anime videos in Douyin Creator Center using computer use. Supports 抖音定时发布、发布草稿、双封面、五个话题、视频章节、全文总结、合集和排期查重 for recaps, previews, news, edits and MVs.
---

# AnimeFlow · Douyin publishing

Reply in the user's language. See [中文详版](SKILL.zh-CN.md) for Chinese UI steps. Apply the user's latest instructions over the editable anime profile below.

## Scope

Keep planning and preview requests local. Use supplied bookings or an authorized read-only calendar check. Mark unverified availability. Draft-only requests may upload to the intended account when authorized, but must stop before submission. Verify draft persistence. A clear request to schedule the specified videos includes preflight checks and submission. Use immediate publication only on explicit request. The profile grants no publishing authority.

Use computer use on the signed-in [Creator Center](https://creator.douyin.com/creator-micro/content/upload). Check the account and live interface. Resolve material uncertainty about the account, final cut or scope before acting. Preserve the page for user login or verification when needed. Keep credentials, private media, screenshots and real manifests outside public repositories.

## Prepare each post

- Match each final export with its order, runtime, opening and ending, matching subtitles, covers, metadata and slot. Exclude superseded cuts and previews.
- Write a short title with series number and hook, then one or two sentences for the description. Use exactly five distinct hashtags including `#二次元 #动漫推荐 #充能计划` and two relevant specific topics. Check autocomplete and the rendered preview for substitutions, merged tags and duplicates.
- Use matching supplied covers or prepare separate 4:3 landscape and 3:4 portrait compositions from authorized material. Keep faces clear and short high-contrast text and numbering inside safe margins. Use 上传封面 in both orientation tabs. Wait for both saved thumbnails and inspect for cropping, swaps or overwrite.
- Time chapters to the final subtitles or playback. Start at 00:00, advance at meaningful changes and stay within runtime. Give each a title and a specific one-sentence description. Write a short overall summary separating evidence from speculation in trailers. Use 视频章节 → 添加全文总结 and 手动添加 at each cue. Show the external progress bar. Check rounded times, text and count before saving, then read back the saved count. Deliver local chapter text if unsupported.
- Match actual collections by content and description. Prefer 动漫解读 for recaps, the matching month's 动漫新番 for previews, 动漫资讯日报 for news and the relevant edit or MV collection for music cuts. Leave unmatched posts unassigned and flag them. Do not create collections or move unrelated posts without authorization. Separate episode numbers in titles from collection positions.

## Daily anime news on completion

Before both upload and submission of a recurring bulletin, add `--unattended` to the daily check below. Feed the actual scheduler task name and signed-in account on separate stdin lines. Never substitute expected values. Require a matching user-approved local grant and `immediate`. Stop on missing evidence or errors. An ordinary plan grants no permission.

Use only for an explicitly authorized publish-when-ready bulletin. Accept the Beijing edition date, verified final export, measured runtime, final captions, topic changes and sources from `$anime-news-daily`. Use a dated title, the 动漫资讯日报 collection and chapters at actual topic changes. Keep normal cover, summary, tag and permission checks. Each account has one bulletin per Beijing date including weekends, independent of ordinary bookings. Leave other posts untouched.

If this account and issue already have a local success receipt, stop. Otherwise check [work management](https://creator.douyin.com/creator-micro/content/manage), local receipts, drafts and in-progress operations by account, edition date, title variants and content. Resume a draft. Pending, scheduled, manually rescheduled or published issues count as existing. Never retry an ambiguous submission without reconciling it first.

Run `python3 scripts/plan.py --daily-news YYYY-MM-DD --issue-state absent` with the actual date and verified state. This is an offline check. Use `exists` for an existing issue and `unknown` for uncertainty. Only use `absent` after confirming no existing or concurrent submission. Never submit on `skip`, `verify` or `wrong_date`. The latter two exit 1.

For `immediate`, once the verified post is ready, recheck the date, account, form and duplicate status, select 立即发布 and submit once. Do not wait for a clock time, apply ordinary slots or backfill a previous date. Record the submission response as described below.

## Plan ordinary posts offline

Check [work management](https://creator.douyin.com/creator-micro/content/manage) across the target dates, including published, pending review and scheduled items. Reconcile existing episodes by title, runtime and content before counting remaining posts. For the independent morning-news profile, exclude dates occupied solely by that bulletin. Reserve other occupied dates. Keep episode order, splitting the plan around existing bookings if necessary.

Run [plan.py](scripts/plan.py) from this skill folder. It reads no live data. Repeat `--busy` for each occupied date. This synthetic example fixes the clock. Omit `--now` and replace example dates for real proposals.

```sh
python3 scripts/plan.py --count 3 --now "2030-06-07 11:00" --busy 2030-06-08
```

For optional default-profile checks, replace `--count 3` with `--check posts.json` using a local list in publication order. Round duration up to whole seconds. Chapters are [start second, title, description].

```json
[{"title":"乐队解说①｜她为什么没赴约？","tags":["#二次元","#动漫推荐","#充能计划","#乐队","#动漫解说"],"duration_seconds":85,"summary":"排练室里少了一个人。直到收到那封信，队友才知道她为什么没来。","chapters":[[0,"空着的位置","排练开始了，主唱却一直没到。"],[38,"迟来的信","一封信让队友重新理解了那次缺席。"]]}]
```

Defaults are one post per Beijing date, weekdays 12:50 then 17:50, weekends 10:50. Override with `--start YYYY-MM-DD`, repeated `--weekday HH:MM` or `--weekend HH:MM` in preference order. Adapt `--hours 2 --days 14` to the live window. The offline title, chapter title, chapter description and summary limits are 30, 12, 100 and 200 characters. Check live counters and handle custom policies separately. Exit 1 reports unscheduled items. Exit 2 indicates invalid input. Leave overflow pending.

## Submit and record the receipt

1. Process one post at a time. Before assigning a position to a new post, use the latest collection picker to prevent collisions.
2. Recheck the title, five hashtags, covers, chapters and collection position. After changing collections or reopening a draft, verify 公开, 不允许保存 and disclosures. Apply authorized preferences where permitted without asking again. Optional prompts need not block submission. Resolve recoverable errors. Preserve the draft and record any unresolved mandatory checks.
3. For scheduled posts, verify 定时发布, the minute and date after closing the picker and the live availability immediately before submitting. Resolve blocking notices. Submit the authorized post once. Never fall back to immediate posting.
4. An explicit 「发布成功」 completes submission. Record the Beijing time and exact receipt, then end platform work for that post. Leave further checks to the user. Do not reopen work management or collections, poll review or visibility, or schedule follow-up checks. Reuse existing success receipts without resubmitting. Only if the result is ambiguous or timed out without a receipt, check work management to determine whether submission went through. Never retry an uncertain submission. Pending review counts as submitted.
5. Report the title, Beijing time, exact receipt, selected collection, chapter count, cover location and exceptions. Do not infer approval, public visibility or confirmed collection membership from the success message.
