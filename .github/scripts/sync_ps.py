import os
import re
import subprocess
from datetime import datetime, timedelta, timezone
from urllib.parse import quote, unquote

kst = timezone(timedelta(hours=9))
today = datetime.now(kst).strftime("%Y-%m-%d")

PLATFORMS = {
    "baekjoon": {
        "name": "Baekjoon",
        "doc": "docs/BAEKJOON.md",
        "badge": "[![Baekjoon](https://img.shields.io/badge/Baekjoon-0076C0?style=flat-square)](https://www.acmicpc.net)",
    },
    "programmers": {
        "name": "Programmers",
        "doc": "docs/PROGRAMMERS.md",
        "badge": "[![Programmers](https://img.shields.io/badge/Programmers-1E2B37?style=flat-square)](https://school.programmers.co.kr)",
    },
    "swea": {
        "name": "SWEA",
        "doc": "docs/SWEA.md",
        "badge": "[![SWEA](https://img.shields.io/badge/SWEA-0057B8?style=flat-square)](https://swexpertacademy.com)",
    },
    "leetcode": {
        "name": "LeetCode",
        "doc": "docs/LEETCODE.md",
        "badge": "[![LeetCode](https://img.shields.io/badge/LeetCode-FFA116?style=flat-square&logo=leetcode&logoColor=white)](https://leetcode.com)",
    },
}

EXT_LANG_MAP = {
    ".py": "Python",
    ".cpp": "C++",
    ".c": "C",
    ".java": "Java",
    ".js": "JavaScript",
    ".ts": "TypeScript",
    ".kt": "Kotlin",
    ".swift": "Swift",
    ".go": "Go",
    ".rs": "Rust",
    ".cs": "C#",
}

RECENT_LIMIT = 10
ZERO_SHA = "0000000000000000000000000000000000000000"


def encode_path(parts: list[str]) -> str:
    return "/".join(quote(p, safe="") for p in parts)


def decode_path(encoded_rel: str) -> list[str]:
    return [unquote(p) for p in encoded_rel.split("/")]


def format_level(platform: str, raw_level: str) -> str:
    if platform == "programmers":
        m = re.search(r"(\d+)", raw_level)
        return f"Lv. {m.group(1)}" if m else raw_level
    if platform == "swea":
        return raw_level.upper()
    return raw_level.capitalize()


def get_changed_files() -> set[str]:
    before_sha = os.environ.get("BEFORE_SHA", "").strip()
    target_sha = os.environ.get("TARGET_SHA", "HEAD").strip() or "HEAD"

    try:
        if before_sha and before_sha != ZERO_SHA:
            cmd = [
                "git",
                "-c",
                "core.quotepath=false",
                "diff",
                "--name-only",
                "--diff-filter=AM",
                before_sha,
                target_sha,
            ]
        else:
            cmd = [
                "git",
                "-c",
                "core.quotepath=false",
                "diff-tree",
                "--no-commit-id",
                "--name-only",
                "-r",
                "--diff-filter=AM",
                target_sha,
            ]
        out = subprocess.check_output(cmd).decode("utf-8").splitlines()
        return set(out)
    except Exception:
        return set()


def parse_existing_rows(path: str) -> list[dict]:
    """기존 docs/ALL.md의 이력을 파싱하되, 디스크에서 삭제된 파일의 깨진 링크는 자동 제외"""
    rows = []
    if not os.path.exists(path):
        return rows

    with open(path, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    order = 0
    for line in lines:
        if (
            not line.startswith("|")
            or line.startswith("| 날짜")
            or line.startswith("| :---:")
        ):
            continue
        cols = [c.strip() for c in line.split("|")]
        if len(cols) < 6:
            continue
        date_str = cols[1]
        problem_col = cols[4]
        lang_str = cols[5]

        m = re.search(r"\]\(\.\./([^)]+)\)", problem_col)
        if not m:
            continue

        raw_encoded = m.group(1)
        decoded_parts = decode_path(raw_encoded)
        if len(decoded_parts) != 3 or decoded_parts[0] not in PLATFORMS:
            continue

        disk_path = os.path.join(*decoded_parts)
        if not os.path.exists(disk_path):
            # 파일이 삭제되었거나 이름이 변경된 경우 깨진 링크 자동 정리
            continue

        plat_key, raw_level, dec_filename = decoded_parts
        title_no_ext, ext = os.path.splitext(dec_filename)
        if ext not in EXT_LANG_MAP:
            continue

        normalized_encoded = encode_path(decoded_parts)
        stars = problem_col.count("⭐")

        rows.append(
            {
                "platform": plat_key,
                "badge": PLATFORMS[plat_key]["badge"],
                "level": format_level(plat_key, raw_level),
                "title": title_no_ext,
                "encoded_path": normalized_encoded,
                "language": lang_str,
                "date": date_str,
                "stars": stars,
                "order": order,
            }
        )
        order += 1
    return rows


def extract_date_from_header(file_path: str) -> str:
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            for _ in range(10):
                line = f.readline()
                if not line:
                    break
                m = re.search(r"풀이 날짜:\s*(\d{4}-\d{2}-\d{2})", line)
                if m:
                    return m.group(1)
    except Exception:
        pass
    return today


def main():
    os.makedirs("docs", exist_ok=True)
    changed_files = get_changed_files()

    # 1. 기존 아카이브 이력 로드 (삭제된 파일의 행은 자동 정리됨)
    history_rows = parse_existing_rows("docs/ALL.md")
    recorded_paths = {r["encoded_path"] for r in history_rows}

    # 2. 아카이브에 아직 없는 기존 파일 초기 등록
    for plat_key, meta in PLATFORMS.items():
        if not os.path.exists(plat_key):
            continue
        for root, _, files in os.walk(plat_key):
            for fname in files:
                full_path = os.path.join(root, fname).replace("\\", "/")
                parts = full_path.split("/")
                if len(parts) != 3:
                    continue
                _, raw_level, filename = parts
                title_no_ext, ext = os.path.splitext(filename)
                if ext not in EXT_LANG_MAP:
                    continue

                encoded = encode_path(parts)
                if encoded not in recorded_paths and full_path not in changed_files:
                    item_date = extract_date_from_header(full_path)
                    history_rows.append(
                        {
                            "platform": plat_key,
                            "badge": meta["badge"],
                            "level": format_level(plat_key, raw_level),
                            "title": title_no_ext,
                            "encoded_path": encoded,
                            "language": EXT_LANG_MAP[ext],
                            "date": item_date,
                            "stars": 0,
                            "order": len(history_rows),
                        }
                    )
                    recorded_paths.add(encoded)

    # 3. 이번 푸시에서 추가/수정된 파일 처리
    for full_path in sorted(changed_files):
        if not os.path.exists(full_path):
            continue
        parts = full_path.split("/")
        if len(parts) != 3 or parts[0] not in PLATFORMS:
            continue
        plat_key, raw_level, filename = parts
        title_no_ext, ext = os.path.splitext(filename)
        if ext not in EXT_LANG_MAP:
            continue

        encoded = encode_path(parts)
        same_problem_rows = [r for r in history_rows if r["encoded_path"] == encoded]
        today_existing = next(
            (r for r in same_problem_rows if r["date"] == today), None
        )

        if today_existing:
            today_existing["language"] = EXT_LANG_MAP[ext]
            today_existing["order"] = -1
        else:
            prev_count = len(same_problem_rows)
            history_rows.append(
                {
                    "platform": plat_key,
                    "badge": PLATFORMS[plat_key]["badge"],
                    "level": format_level(plat_key, raw_level),
                    "title": title_no_ext,
                    "encoded_path": encoded,
                    "language": EXT_LANG_MAP[ext],
                    "date": today,
                    "stars": prev_count,
                    "order": -1,
                }
            )

    # 4. 최신순 정렬
    history_rows.sort(key=lambda x: (-int(x["date"].replace("-", "")), x["order"]))
    for idx, r in enumerate(history_rows):
        r["order"] = idx

    total_solves = len(history_rows)
    unique_total = len({r["encoded_path"] for r in history_rows})

    # 5. docs/ALL.md 작성
    all_lines = [
        f"### 전체 풀이 기록 · {unique_total}문제 (총 {total_solves}회 풀이)",
        "",
        "[← 메인으로 돌아가기](../README.md)",
        "",
        "| 날짜 | 플랫폼 | 난이도 | 문제 | 언어 |",
        "| :---: | :---: | :---: | :--- | :---: |",
    ]
    for it in history_rows:
        star_str = f" {'⭐' * it['stars']}" if it["stars"] > 0 else ""
        link = f"[{it['title']}{star_str}](../{it['encoded_path']})"
        all_lines.append(
            f"| {it['date']} | {it['badge']} | {it['level']} | {link} | {it['language']} |"
        )

    with open("docs/ALL.md", "w", encoding="utf-8") as f:
        f.write("\n".join(all_lines).strip() + "\n")

    # 6. 플랫폼별 docs/{PLATFORM}.md 작성
    plat_stats = {}
    for plat_key, meta in PLATFORMS.items():
        plat_items = [it for it in history_rows if it["platform"] == plat_key]
        u_cnt = len({it["encoded_path"] for it in plat_items})
        t_cnt = len(plat_items)
        plat_stats[plat_key] = (u_cnt, t_cnt)

        p_lines = [
            f"### {meta['badge']} · {u_cnt}문제 (총 {t_cnt}회 풀이)",
            "",
            "[← 메인으로 돌아가기](../README.md)",
            "",
            "| 날짜 | 난이도 | 문제 | 언어 |",
            "| :---: | :---: | :--- | :---: |",
        ]
        for it in plat_items:
            star_str = f" {'⭐' * it['stars']}" if it["stars"] > 0 else ""
            link = f"[{it['title']}{star_str}](../{it['encoded_path']})"
            p_lines.append(
                f"| {it['date']} | {it['level']} | {link} | {it['language']} |"
            )

        with open(meta["doc"], "w", encoding="utf-8") as f:
            f.write("\n".join(p_lines).strip() + "\n")

    # 7. 루트 README.md 작성
    recent_items = history_rows[:RECENT_LIMIT]

    def make_archive_badge(
        label: str, count: int, color: str, doc_path: str, logo: str = ""
    ) -> str:
        url = f"https://img.shields.io/badge/{label}-{count}-374151?style=for-the-badge&labelColor={color}{logo}"
        return f"[![{label}]({url})](./{doc_path})"

    archive_badges = " ".join(
        [
            make_archive_badge("ALL", unique_total, "111827", "docs/ALL.md"),
            make_archive_badge(
                "BAEKJOON",
                plat_stats["baekjoon"][0],
                PLATFORMS["baekjoon"]["color"],
                PLATFORMS["baekjoon"]["doc"],
            ),
            make_archive_badge(
                "PROGRAMMERS",
                plat_stats["programmers"][0],
                PLATFORMS["programmers"]["color"],
                PLATFORMS["programmers"]["doc"],
            ),
            make_archive_badge(
                "SWEA",
                plat_stats["swea"][0],
                PLATFORMS["swea"]["color"],
                PLATFORMS["swea"]["doc"],
            ),
            make_archive_badge(
                "LEETCODE",
                plat_stats["leetcode"][0],
                PLATFORMS["leetcode"]["color"],
                PLATFORMS["leetcode"]["doc"],
                PLATFORMS["leetcode"]["logo"],
            ),
        ]
    )

    readme_lines = [
        "### Algorithm One-day One-solve",
        "",
        "연동 및 자동 업로드 설정 방법은 [GUIDE.md](./GUIDE.md)를 참고하세요.  ",
        "다른 날짜에 동일 문제를 다시 풀이할 경우 기존 기록은 유지되며, 새 기록의 문제명 우측에 `⭐` 표시가 누적됩니다.",
        "",
        "<br>",
        "",
        "#### Archive",
        "",
        archive_badges,
        "",
        "<br>",
        "",
        f"#### 최근 풀이 기록 (최대 {RECENT_LIMIT}개)",
        "",
        "| 날짜 | 플랫폼 | 난이도 | 문제 | 언어 |",
        "| :---: | :---: | :---: | :--- | :---: |",
    ]

    for it in recent_items:
        star_str = f" {'⭐' * it['stars']}" if it["stars"] > 0 else ""
        link = f"[{it['title']}{star_str}](./{it['encoded_path']})"
        readme_lines.append(
            f"| {it['date']} | {it['badge']} | {it['level']} | {link} | {it['language']} |"
        )

    with open("README.md", "w", encoding="utf-8") as f:
        f.write("\n".join(readme_lines).strip() + "\n")


if __name__ == "__main__":
    main()
