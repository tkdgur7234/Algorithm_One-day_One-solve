import os
import re
import subprocess
from datetime import datetime, timedelta, timezone

kst = timezone(timedelta(hours=9))
today = datetime.now(kst).strftime("%Y-%m-%d")

cmd = [
    "git",
    "diff-tree",
    "--no-commit-id",
    "--name-only",
    "-r",
    "--diff-filter=A",
    "HEAD",
]
added_files = subprocess.check_output(cmd).decode("utf-8").splitlines()

platform_map = {
    "baekjoon": ("Baekjoon", "#### Baekjoon"),
    "programmers": ("Programmers", "#### Programmers"),
    "swea": ("SWEA", "#### SWEA"),
    "leetcode": ("LeetCode", "#### LeetCode"),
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
        return raw_level.upper()  # d1 -> D1, d2 -> D2
    return raw_level.capitalize()  # medium -> Medium, silver -> Silver


def insert_row(content: str, section_prefix: str, new_row: str) -> str:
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

    idx = divider_idx + 1
    while idx < len(lines) and lines[idx].startswith("|"):
        if lines[idx].strip() == new_row.strip():
            return content
        idx += 1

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
for file_path in added_files:
    parts = file_path.split("/")
    # 예: swea/d2/1954. 달팽이 숫자.py (총 3단계 경로)
    if len(parts) == 3 and parts[0] in platform_map:
        platform_key, raw_level, filename = parts
        name_without_ext, ext = os.path.splitext(filename)
        if ext not in ext_lang_map:
            continue

        display_platform, section_header = platform_map[platform_key]
        display_level = format_level(platform_key, raw_level)
        language = ext_lang_map[ext]
        encoded_path = "/".join(p.replace(" ", "%20") for p in parts)
        link = f"[{name_without_ext}](./{encoded_path})"

        all_row = (
            f"| {today} | {display_platform} | {display_level} | {link} | {language} |"
        )
        plat_row = f"| {today} | {display_level} | {link} | {language} |"

        updated = insert_row(updated, "#### 전체 풀이 기록", all_row)
        updated = insert_row(updated, section_header, plat_row)

if updated != content:
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(updated.strip() + "\n")
