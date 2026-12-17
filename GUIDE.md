# PS-Archiver 설치 및 연동 가이드

**PS-Archiver**는 백준(BOJ)·프로그래머스 풀이를 정답 판정 즉시 GitHub에 업로드하고, GitHub Actions를 통해 `README.md`(최근 10건 대시보드)와 `docs/*.md`(전체·플랫폼별 아카이브)를 자동 집계하는 시스템입니다.

---

## 1. 저장소 생성 (Use this template)

1. [ps-archiver-template/PS-Archiver](https://github.com/ps-archiver-template/PS-Archiver) 우측 상단의 **`Use this template`** → **`Create a new repository`**를 클릭합니다.
2. Repository name(예: `PS-Archiver`)을 입력하고 생성합니다. (Public / Private 모두 사용 가능)
3. 생성된 본인 저장소의 **Settings > Actions > General > Workflow permissions**에서 **`Read and write permissions`**가 선택되어 있는지 확인합니다.

---

## 2. GitHub Fine-grained PAT 발급

1. GitHub 우측 상단 프로필 → **Settings** → 좌측 하단 **Developer settings** → **Personal access tokens** → **Fine-grained tokens** → **Generate new token**을 클릭합니다.
2. **Repository access**에서 `Only select repositories`를 선택하고 방금 생성한 본인 저장소를 지정합니다.
3. **Permissions > Repository permissions**에서 **`Contents`** 권한을 **`Read and write`**로 설정한 뒤 토큰을 생성해 복사합니다.

---

## 3. 브라우저 유저스크립트 설치 (BOJ & Programmers 자동 업로드)

1. 크롬 또는 엣지 브라우저에 **Violentmonkey**(또는 Tampermonkey) 확장 프로그램을 설치합니다.
2. [ps_auto_uploader.user.js](https://raw.githubusercontent.com/tkdgur7234/PS-Archiver/main/scripts/ps_auto_uploader.user.js) 링크를 열어 확장 프로그램에 설치합니다.
3. 브라우저 우측 상단 확장 프로그램 아이콘 → **`[PS-Archiver] GitHub 설정 (레포지토리 & 토큰)`** 메뉴를 차례로 클릭해 아래 값을 입력합니다.
   - **저장소:** `본인아이디/PS-Archiver`
   - **브랜치:** `main`
   - **토큰:** 2단계에서 발급받은 Fine-grained PAT

---

## 4. SWEA · LeetCode 수동 업로드 규칙

브라우저 자동 업로드가 지원되지 않는 플랫폼은 로컬이나 웹에서 아래 경로 규칙에 맞춰 파일만 푸시하면 GitHub Actions가 자동으로 집계합니다.

- **경로 규칙:** `{플랫폼}/{난이도}/{문제번호}. {문제제목}.{확장자}`
- **예시:**
  - `swea/d2/2001. 파리 퇴치.py`
  - `leetcode/easy/1. Two Sum.py`
  - `leetcode/medium/15. 3Sum.cpp`

---

## 5. 복습 이력(`⭐`) 누적 규칙

- **다른 날짜 재풀이:** 기존 풀이 날짜 행은 아카이브에 그대로 보존되며, 새 날짜 행의 문제명 우측에 `⭐`가 누적됩니다.
- **같은 날짜 재풀이:** 중복 행이나 별표를 늘리지 않고 해당 날짜의 코드 파일만 최신 버전으로 덮어씁니다.