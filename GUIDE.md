# 알고리즘 자동 업로드 및 기록 가이드

이 저장소는 **Violentmonkey 유저스크립트**와 **GitHub Actions**를 결합하여, 백준(BOJ)과 프로그래머스 정답 코드를 브라우저에서 즉시 커밋하고 SWEA·LeetCode 수동 풀이 파일까지 루트 `README.md`에 최신순으로 통합 기록하는 템플릿입니다.

---

## 1. 사전 준비 (최초 1회)

### 1) Violentmonkey 설치
사용 중인 브라우저에 맞는 확장 프로그램을 설치합니다.
- **Firefox:** [Firefox Add-ons - Violentmonkey](https://addons.mozilla.org/firefox/addon/violentmonkey/)
- **Chrome / Edge / Whale:** [Chrome Web Store - Violentmonkey](https://chromewebstore.google.com/detail/violentmonkey/jinjaccalgkegednnccohejagnlnfdag)

### 2) GitHub Personal Access Token (Fine-grained PAT) 발급
1. GitHub 우측 상단 프로필 클릭 > **Settings** > 좌측 맨 아래 **Developer settings** 클릭
2. **Personal access tokens** > **Fine-grained tokens** > **Generate new token** 클릭
3. **Token name:** `ps-auto-uploader` 입력 후 만료일(Expiration) 설정
4. **Repository access:** `Only select repositories` 선택 후 본인의 알고리즘 저장소 선택
5. **Permissions > Repository permissions:** **`Contents`** 항목을 **`Read and write`**로 변경
6. **Generate token** 클릭 후 발급된 `github_pat_...` 토큰 복사

<!-- ![토큰 권한 설정](./docs/images/01-token.png) -->

---

## 2. 백준 & 프로그래머스 자동 업로드 설정

1. 이 저장소를 **Fork** 하거나 동일 구조로 새 레포지토리를 생성합니다.
2. 브라우저 우측 상단 **Violentmonkey 아이콘** 클릭 > **`+` (새 스크립트 생성)** 클릭
3. 기존 기본 코드를 모두 지우고 [`scripts/ps_auto_uploader.user.js`](./scripts/ps_auto_uploader.user.js)의 전체 코드를 붙여넣은 뒤 저장(`Ctrl + S` / `Cmd + S`)합니다.

<!-- ![스크립트 등록](./docs/images/02-script.png) -->

4. 백준(`www.acmicpc.net`) 또는 프로그래머스(`school.programmers.co.kr`) 페이지에 접속한 뒤 새로고침합니다.
5. 브라우저 우측 상단 **Violentmonkey 아이콘**을 클릭하면 나타나는 **`[PS Uploader] GitHub 설정 (레포지토리 & 토큰)`** 메뉴를 클릭합니다.

<!-- ![설정 메뉴](./docs/images/03-menu.png) -->

6. 안내 창에 따라 순서대로 입력합니다:
   - **저장소 경로:** `본인아이디/레포지토리이름` (예: `tkdgur7234/Algorithm_One-day_One-solve`)
   - **브랜치명:** `main` (기본값이 `master`인 경우 `master` 입력)
   - **GitHub Token:** 1단계에서 복사한 `github_pat_...` 토큰

### 자동 생성 경로 규칙
정답 판정 시 하위 난이도 폴더(`platinum`, `lv4` 등)가 없어도 자동으로 생성되며, 문제 폴더 안에 코드와 요약 파일이 함께 저장됩니다.
- **백준:** `baekjoon/{티어}/{문제번호}. {문제제목}/solution.{확장자}` 및 `README.md`
- **프로그래머스:** `programmers/lv{레벨}/{문제번호}. {문제제목}/solution.{확장자}` 및 `README.md`

---

## 3. SWEA & LeetCode 수동 업로드 및 README 자동 동기화 (GitHub Actions)

유저스크립트가 지원하지 않는 **SWEA**, **LeetCode** 문제를 로컬에서 푼 경우, 별도의 문제 폴더나 개별 `README.md`를 만들 필요 없이 **난이도 폴더 아래에 단일 코드 파일만 추가해 `git push`** 하면 GitHub Actions(`.github/workflows/sync_manual_ps.yml`)가 자동으로 루트 `README.md` 표에 등록합니다.

### 1) GitHub Actions 권한 설정 (최초 1회)
Actions가 `README.md`를 수정해 커밋할 수 있도록 권한을 허용해야 합니다.
1. 레포지토리 상단 **Settings** > 좌측 메뉴 **Actions** > **General** 이동
2. 하단 **Workflow permissions** 항목에서 **`Read and write permissions`** 선택 후 **Save** 클릭

### 2) 수동 추가 파일 경로 규칙
반드시 `{플랫폼}/{난이도}/{문제번호}. {문제제목}.{확장자}` 3단계 경로 깊이를 지켜야 Actions가 인식합니다.
- **SWEA 예시:** `swea/d2/1954. 달팽이 숫자.py` (표에는 `D2`로 자동 표기)
- **LeetCode 예시:** `leetcode/medium/3. Longest Substring Without Repeating Characters.py` (표에는 `Medium`으로 자동 표기)
- **백준/프로그래머스 수동 추가 시:** `baekjoon/silver/1244. 스위치 켜고 끄기.py`

---

## 4. 작업 시 주의사항 (Git 충돌 방지)

- 브라우저의 유저스크립트가 원격 `main` 브랜치에 직접 커밋을 생성하므로, 로컬 PC에서 `GUIDE.md`나 수동 풀이 파일을 수정·추가하기 전에는 반드시 **`git pull origin main`**을 먼저 실행해 원격 상태와 동기화하세요.