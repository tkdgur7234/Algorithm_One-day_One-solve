import os
import re
import subprocess
from datetime import datetime, timedelta, timezone

kst = timezone(timedelta(hours=9))
today = datetime.now(kst).strftime("%Y-%m-%d")

cmd = [
    "git",
    "-c",
    "core.quotepath=false",
    "diff-tree",
    "--no-commit-id",
    "--name-only",
    "-r",
    "--diff-filter=AM",
    "HEAD",
]
changed_files = subprocess.check_output(cmd).decode("utf-8").splitlines()

platform_badges = {
    "baekjoon": "[![Baekjoon](https://img.shields.io/badge/Baekjoon-0076C0?style=flat-square)](https://www.acmicpc.net)",
    "programmers": "[![Programmers](https://img.shields.io/badge/Programmers-1E2B37?style=flat-square)](https://school.programmers.co.kr)",
    "swea": "[![SWEA](https://img.shields.io/badge/SWEA-0057B8?style=flat-square)](https://swexpertacademy.com)",
    "leetcode": "[![LeetCode](https://img.shields.io/badge/LeetCode-FFA116?style=flat-square&logo=leetcode&logoColor=white)](https://leetcode.com)",
}

ext_lang_map = {
    ".py": "Python",
    ".cpp": "C++",
    ".c": "C",
    ".java": "Java",
    ".js": "JavaScript",
    ".ts": "TypeScript",
    ".kt": "Kotlin",
    ".go": "Go",
    ".rs": "Rust",
}


def format_level(platform: str, raw_level: str) -> str:
    if platform == "programmers":
        m = re.search(r"(\d+)", raw_level)
        return f"Lv. {m.group(1)}" if m else raw_level
    if platform == "swea":
        return raw_level.upper()
    return raw_level.capitalize()


def upsert_row(
    content: str, section_prefix: str, build_row_fn, link_target: str, today_date: str
) -> str:
    lines = content.splitlines()
    header_idx = next(
        (i for i, l in enumerate(lines) if l.startswith(section_prefix)), -1
    )
    if header_idx == -1:
        return content

    divider_idx = -1
    for i in range(header_idx + 1, len(lines)):
        if lines[i].startswith("#### "):
            break
        if lines[i].startswith("| :---:"):
            divider_idx = i
            break
    if divider_idx == -1:
        return content

    existing_idx = -1
    existing_stars = 0
    existing_date = ""

    idx = divider_idx + 1
    while idx < len(lines) and lines[idx].startswith("|"):
        if link_target in lines[idx]:
            existing_idx = idx
            cols = [c.strip() for c in lines[idx].split("|")]
            existing_date = cols[1] if len(cols) > 1 else ""
            existing_stars = lines[idx].count("⭐")
            break
        idx += 1

    next_stars = 0
    if existing_idx != -1:
        next_stars = (
            existing_stars if existing_date == today_date else existing_stars + 1
        )
        lines.pop(existing_idx)

    star_suffix = f" {'⭐' * next_stars}" if next_stars > 0 else ""
    new_row = build_row_fn(star_suffix)

    lines.insert(divider_idx + 1, new_row)

    row_count = 0
    for i in range(divider_idx + 1, len(lines)):
        if lines[i].startswith("|"):
            row_count += 1
        else:
            break
    lines[header_idx] = f"{section_prefix} · {row_count}"
    return "\n".join(lines)


readme_path = "README.md"
if not os.path.exists(readme_path):
    exit(0)

with open(readme_path, "r", encoding="utf-8") as f:
    content = f.read()

updated = content
for file_path in changed_files:
    parts = file_path.split("/")
    if len(parts) == 3 and parts[0] in platform_badges:
        platform_key, raw_level, filename = parts
        name_without_ext, ext = os.path.splitext(filename)
        if ext not in ext_lang_map:
            continue

        badge = platform_badges[platform_key]
        display_level = format_level(platform_key, raw_level)
        language = ext_lang_map[ext]
        encoded_path = "/".join(p.replace(" ", "%20") for p in parts)
        link_target = f"](./{encoded_path})"

        build_all = (
            lambda s, b=badge, lv=display_level, nm=name_without_ext, ep=encoded_path, lg=language: (
                f"| {today} | {b} | {lv} | [{nm}{s}](./{ep}) | {lg} |"
            )
        )
        build_plat = (
            lambda s, lv=display_level, nm=name_without_ext, ep=encoded_path, lg=language: (
                f"| {today} | {lv} | [{nm}{s}](./{ep}) | {lg} |"
            )
        )

        updated = upsert_row(
            updated, "#### 전체 풀이 기록", build_all, link_target, today
        )
        updated = upsert_row(updated, f"#### {badge}", build_plat, link_target, today)

if updated != content:
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(updated.strip() + "\n")
