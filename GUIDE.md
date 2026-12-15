# 📖 알고리즘 자동 업로드 스크립트 설치 및 사용 가이드

이 저장소는 **Violentmonkey 유저스크립트**와 **GitHub REST API**를 연동하여, 별도의 크롬 확장 프로그램 없이 백준(BOJ)과 프로그래머스 정답 코드를 자동으로 커밋하고 루트 `README.md` 풀이 목록을 최신순으로 갱신하는 템플릿입니다.

---

## 1. 사전 준비 (최초 1회)

### ① Violentmonkey 설치
사용 중인 브라우저에 맞는 확장 프로그램을 설치합니다.
- **Firefox:** [Firefox Add-ons - Violentmonkey](https://addons.mozilla.org/firefox/addon/violentmonkey/)
- **Chrome / Edge / Whale:** [Chrome Web Store - Violentmonkey](https://chromewebstore.google.com/detail/violentmonkey/jinjaccalgkegednnccohejagnlnfdag)

### ② GitHub Personal Access Token (Fine-grained PAT) 발급
1. GitHub 우측 상단 프로필 클릭 > **Settings** > 좌측 맨 아래 **Developer settings** 클릭
2. **Personal access tokens** > **Fine-grained tokens** > **Generate new token** 클릭
3. **Token name:** `ps-auto-uploader` 입력 후 만료일(Expiration) 설정
4. **Repository access:** `Only select repositories` 선택 후 본인의 알고리즘 저장소 선택
5. **Permissions > Repository permissions:** **`Contents`** 항목을 **`Read and write`**로 변경
6. **Generate token** 클릭 후 발급된 `github_pat_...` 토큰 복사

---

## 2. 유저스크립트 등록 및 설정

1. 이 저장소를 **Fork** 하거나 동일 구조로 새 레포지토리를 생성합니다.
2. 브라우저 우측 상단 **Violentmonkey 아이콘** 클릭 > **`+` (새 스크립트 생성)** 클릭
3. 기존 기본 코드를 모두 지우고 [`scripts/ps_auto_uploader.user.js`](./scripts/ps_auto_uploader.user.js)의 전체 코드를 붙여넣은 뒤 저장(`Ctrl + S`)합니다.
4. 백준(`www.acmicpc.net`) 또는 프로그래머스(`school.programmers.co.kr`) 페이지에 접속합니다.
5. 브라우저 우측 상단 **Violentmonkey 아이콘**을 클릭하면 나타나는 **`[PS Uploader] GitHub 설정 (레포지토리 & 토큰)`** 메뉴를 클릭합니다.
6. 안내 창에 따라 순서대로 입력합니다:
   - **저장소 경로:** `본인아이디/레포지토리이름` (예: `tkdgur7234/Algorithm_One-day_One-solve`)
   - **브랜치명:** `main` (기본값이 `master`인 경우 `master` 입력)
   - **GitHub Token:** 1단계에서 복사한 `github_pat_...` 토큰

---

## 3. 자동 분류 및 README 갱신 규칙

- **디렉터리 자동 생성:** 하위 난이도 폴더(`platinum`, `diamond`, `lv4`, `lv5` 등)를 미리 만들어 두지 않아도 정답 제출 시 GitHub API가 경로를 자동으로 생성합니다.
  - 백준: `baekjoon/{티어}/{문제번호}. {문제제목}/solution.{확장자}`
  - 프로그래머스: `programmers/lv{레벨}/{문제번호}. {문제제목}/solution.{확장자}`
- **README.md 자동 업데이트:** 문제를 풀 때마다 루트 `README.md`의 **[전체 풀이 기록]** 표 최상단과 **[해당 플랫폼]** 표 최상단에 한 줄씩 추가되며, 섹션별 누적 문제 수가 자동 계산됩니다.