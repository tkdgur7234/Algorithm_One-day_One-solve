import os
import re
import subprocess
from datetime import datetime, timedelta, timezone

kst = timezone(timedelta(hours=9))
today = datetime.now(kst).strftime("%Y-%m-%d")

# 한글 경로 깨짐 방지(-c core.quotepath=false) 및 추가(A)·수정(M) 파일 모두 감지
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


def insert_row(
    content: str, section_prefix: str, new_row: str, link_target: str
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

    # 동일 문제 링크가 이미 표에 있으면 중복 삽입 방지
    idx = divider_idx + 1
    while idx < len(lines) and lines[idx].startswith("|"):
        if link_target in lines[idx]:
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
        link = f"[{name_without_ext}](./{encoded_path})"

        all_row = f"| {today} | {badge} | {display_level} | {link} | {language} |"
        plat_row = f"| {today} | {display_level} | {link} | {language} |"

        updated = insert_row(
            updated, "#### 전체 풀이 기록", all_row, f"](./{encoded_path})"
        )
        updated = insert_row(updated, f"#### {badge}", plat_row, f"](./{encoded_path})")

if updated != content:
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(updated.strip() + "\n")
