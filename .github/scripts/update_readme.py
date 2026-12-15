import os
import shutil
import subprocess
from datetime import datetime, timedelta, timezone

kst = timezone(timedelta(hours=9))
today = datetime.now(kst).strftime("%Y-%m-%d")

cmd = ["git", "diff-tree", "--no-commit-id", "--name-only", "-r", "HEAD"]
changed_files = subprocess.check_output(cmd).decode("utf-8").splitlines()

platform_map = {
    "백준": "baekjoon",
    "프로그래머스": "programmers",
    "SWEA": "swea",
    "LeetCode": "leetcode",
    "Goorm": "goorm",
}

new_entries = []
moved_dirs = set()

for file_path in changed_files:
    parts = file_path.split("/")
    # 백준허브 기본 경로 감지 (예: 프로그래머스/1/181871. 문제명/README.md)
    if len(parts) >= 4 and parts[0] in platform_map and parts[-1] == "README.md":
        raw_platform = parts[0]
        raw_level = parts[1]
        problem_title = parts[2]

        eng_platform = platform_map[raw_platform]
        # 프로그래머스 레벨(0, 1, 2...)은 lv0, lv1 형태로 변환, 백준 티어는 소문자 변환
        if eng_platform == "programmers" and raw_level.isdigit():
            eng_level = f"lv{raw_level}"
        else:
            eng_level = raw_level.lower()

        src_dir = "/".join(parts[:-1])
        dst_dir = f"{eng_platform}/{eng_level}/{problem_title}"

        if os.path.exists(src_dir) and src_dir != dst_dir:
            os.makedirs(os.path.dirname(dst_dir), exist_ok=True)
            if os.path.exists(dst_dir):
                shutil.rmtree(dst_dir)
            shutil.move(src_dir, dst_dir)
            moved_dirs.add(raw_platform)

        encoded_path = dst_dir.replace(" ", "%20")
        entry = f"| {today} | {eng_platform} | [{problem_title}](./{encoded_path}) |"
        if entry not in new_entries:
            new_entries.append(entry)

# 비어버린 한글 최상위 폴더 정리
for raw_root in moved_dirs:
    if os.path.exists(raw_root):
        shutil.rmtree(raw_root, ignore_errors=True)

if not new_entries:
    exit(0)

readme_path = "README.md"
header = (
    "# 📚 알고리즘 문제 풀이 기록\n\n"
    "| 풀이 날짜 | 플랫폼 | 문제 번호 및 제목 |\n"
    "| :---: | :---: | :--- |\n"
)

if os.path.exists(readme_path):
    with open(readme_path, "r", encoding="utf-8") as f:
        content = f.read()
else:
    content = header

if "| 풀이 날짜 |" not in content:
    content = header + "\n" + content

lines = content.splitlines()
insert_idx = 0
for i, line in enumerate(lines):
    if line.startswith("| :---:"):
        insert_idx = i + 1
        break

for entry in reversed(new_entries):
    if entry not in content:
        lines.insert(insert_idx, entry)

with open(readme_path, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
