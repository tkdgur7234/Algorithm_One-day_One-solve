import os
import subprocess
from datetime import datetime, timedelta, timezone

# 한국 표준시(KST) 기준 오늘 날짜 구하기
kst = timezone(timedelta(hours=9))
today = datetime.now(kst).strftime("%Y-%m-%d")

# 최근 커밋에서 변경된 파일 경로 가져오기
cmd = ["git", "diff-tree", "--no-commit-id", "--name-only", "-r", "HEAD"]
changed_files = subprocess.check_output(cmd).decode("utf-8").splitlines()

# 플랫폼 폴더명 목록 (백준허브 기본 기준)
platforms = ["백준", "프로그래머스", "SWEA", "LeetCode", "Goorm"]
new_entries = []

for file_path in changed_files:
    parts = file_path.split("/")
    # 플랫폼 폴더 하위에서 README.md가 생성/수정된 경우 문제 정보 추출
    if len(parts) >= 3 and parts[0] in platforms and parts[-1] == "README.md":
        platform = parts[0]
        problem_title = parts[-2]
        folder_path = "/".join(parts[:-1]).replace(" ", "%20")
        entry = f"| {today} | {platform} | [{problem_title}](./{folder_path}) |"
        if entry not in new_entries:
            new_entries.append(entry)

if not new_entries:
    exit(0)

readme_path = "README.md"
header = (
    "# 📚 알고리즘 문제 풀이 기록\n\n"
    "| 풀이 날짜 | 플랫폼 | 문제 번호 및 제목 |\n"
    "| :---: | :---: | :--- |\n"
)

# 기존 README.md 읽기 또는 새로 생성
if os.path.exists(readme_path):
    with open(readme_path, "r", encoding="utf-8") as f:
        content = f.read()
else:
    content = header

if "| 풀이 날짜 |" not in content:
    content = header + "\n" + content

# 표의 헤더 바로 아래에 최신 문제 추가 (최신순 정렬)
lines = content.splitlines()
insert_idx = 0
for i, line in enumerate(lines):
    if line.startswith("| :---:"):
        insert_idx = i + 1
        break

for entry in reversed(new_entries):
    # 이미 동일한 날짜와 문제로 기록되어 있으면 중복 추가 방지
    if entry not in content:
        lines.insert(insert_idx, entry)

with open(readme_path, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
