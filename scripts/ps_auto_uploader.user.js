// ==UserScript==
// @name         PS Auto GitHub Uploader (BOJ & Programmers)
// @namespace    https://github.com/tkdgur7234/Algorithm_One-day_One-solve
// @version      1.5.0
// @description  백준 및 프로그래머스 정답 시 GitHub 자동 업로드 및 플랫폼 컬러 배지 README.md 업데이트
// @match        https://www.acmicpc.net/submit/*
// @match        https://www.acmicpc.net/status*
// @match        https://school.programmers.co.kr/learn/courses/*/lessons/*
// @grant        GM_xmlhttpRequest
// @grant        GM_getValue
// @grant        GM_setValue
// @grant        GM_registerMenuCommand
// @connect      api.github.com
// @connect      solved.ac
// @connect      www.acmicpc.net
// ==/UserScript==

(function () {
  'use strict';

  GM_registerMenuCommand('[PS Uploader] GitHub 설정 (레포지토리 & 토큰)', () => {
    const currentRepo = GM_getValue('github_repo', 'tkdgur7234/Algorithm_One-day_One-solve');
    const repo = prompt('GitHub 저장소를 "아이디/레포이름" 형식으로 입력하세요:', currentRepo);
    if (repo === null) return;

    const currentBranch = GM_getValue('github_branch', 'main');
    const branch = prompt('대상 브랜치 이름을 입력하세요 (예: main):', currentBranch);
    if (branch === null) return;

    const currentToken = GM_getValue('github_token', '');
    const token = prompt('GitHub Fine-grained PAT (Contents Read/Write 권한)를 입력하세요:', currentToken);
    if (token === null) return;

    GM_setValue('github_repo', repo.trim());
    GM_setValue('github_branch', branch.trim() || 'main');
    GM_setValue('github_token', token.trim());
    alert(`설정이 저장되었습니다.\n- 저장소: ${repo.trim()}\n- 브랜치: ${branch.trim() || 'main'}`);
  });

  const PLATFORM_BADGES = {
    baekjoon: '[![Baekjoon](https://img.shields.io/badge/Baekjoon-0076C0?style=flat-square)](https://www.acmicpc.net)',
    programmers: '[![Programmers](https://img.shields.io/badge/Programmers-1E2B37?style=flat-square)](https://school.programmers.co.kr)',
    swea: '[![SWEA](https://img.shields.io/badge/SWEA-0057B8?style=flat-square)](https://swexpertacademy.com)',
    leetcode: '[![LeetCode](https://img.shields.io/badge/LeetCode-FFA116?style=flat-square&logo=leetcode&logoColor=white)](https://leetcode.com)',
  };

  function getConfig() {
    const repoFull = GM_getValue('github_repo', '');
    const branch = GM_getValue('github_branch', 'main');
    const token = GM_getValue('github_token', '');
    const [owner, repo] = repoFull.split('/');
    return { owner, repo, branch, token };
  }

  function getTodayKST() {
    const now = new Date();
    const kst = new Date(now.getTime() + 9 * 60 * 60 * 1000);
    return kst.toISOString().slice(0, 10);
  }

  function sanitizeName(str) {
    return str.replace(/[\\/:*?"<>|]/g, '').replace(/\s+/g, ' ').trim();
  }

  function getExtension(lang) {
    const l = lang.toLowerCase();
    if (l.includes('python') || l.includes('pypy')) return 'py';
    if (l.includes('c++')) return 'cpp';
    if (l === 'c' || l.startsWith('c11') || l.startsWith('c99')) return 'c';
    if (l.includes('java')) return 'java';
    if (l.includes('javascript') || l.includes('node')) return 'js';
    if (l.includes('typescript')) return 'ts';
    if (l.includes('kotlin')) return 'kt';
    if (l.includes('swift')) return 'swift';
    if (l.includes('go')) return 'go';
    if (l.includes('rust')) return 'rs';
    if (l.includes('c#')) return 'cs';
    return 'txt';
  }

  function formatDisplayPlatform(platform) {
    const map = {
      baekjoon: 'Baekjoon',
      programmers: 'Programmers',
      swea: 'SWEA',
      leetcode: 'LeetCode',
    };
    return map[platform] || platform;
  }

  function formatDisplayLevel(platform, rawLevel) {
    if (platform === 'programmers') {
      const numMatch = rawLevel.match(/(\d+)/);
      return numMatch ? `Lv. ${numMatch[1]}` : rawLevel;
    }
    return rawLevel.charAt(0).toUpperCase() + rawLevel.slice(1);
  }

  function toBase64(str) {
    const bytes = new TextEncoder().encode(str);
    let binary = '';
    for (let i = 0; i < bytes.byteLength; i++) {
      binary += String.fromCharCode(bytes[i]);
    }
    return btoa(binary);
  }

  function fromBase64(b64) {
    const binary = atob(b64.replace(/\n/g, ''));
    const bytes = new Uint8Array(binary.length);
    for (let i = 0; i < binary.length; i++) {
      bytes[i] = binary.charCodeAt(i);
    }
    return new TextDecoder().decode(bytes);
  }

  function request(options) {
    return new Promise((resolve, reject) => {
      GM_xmlhttpRequest({
        ...options,
        onload: (res) => resolve(res),
        onerror: (err) => reject(err),
      });
    });
  }

  async function getGitHubFile(path, cfg) {
    const encodedPath = path.split('/').map(encodeURIComponent).join('/');
    const url = `https://api.github.com/repos/${cfg.owner}/${cfg.repo}/contents/${encodedPath}?ref=${cfg.branch}`;
    const res = await request({
      method: 'GET',
      url,
      headers: {
        Authorization: `Bearer ${cfg.token}`,
        Accept: 'application/vnd.github+json',
      },
    });
    if (res.status === 200) {
      return JSON.parse(res.responseText);
    }
    return null;
  }

  async function putGitHubFile(path, content, message, cfg) {
    const existing = await getGitHubFile(path, cfg);
    const encodedPath = path.split('/').map(encodeURIComponent).join('/');
    const url = `https://api.github.com/repos/${cfg.owner}/${cfg.repo}/contents/${encodedPath}`;

    const body = {
      message,
      content: toBase64(content),
      branch: cfg.branch,
    };
    if (existing && existing.sha) {
      body.sha = existing.sha;
    }

    const res = await request({
      method: 'PUT',
      url,
      headers: {
        Authorization: `Bearer ${cfg.token}`,
        Accept: 'application/vnd.github+json',
        'Content-Type': 'application/json',
      },
      data: JSON.stringify(body),
    });

    if (res.status !== 200 && res.status !== 201) {
      throw new Error(`GitHub API Error (${res.status}): ${res.responseText}`);
    }
    return JSON.parse(res.responseText);
  }

  function showToast(msg, isError = false) {
    let toast = document.getElementById('ps-uploader-toast');
    if (!toast) {
      toast = document.createElement('div');
      toast.id = 'ps-uploader-toast';
      Object.assign(toast.style, {
        position: 'fixed',
        bottom: '24px',
        right: '24px',
        zIndex: '999999',
        padding: '12px 18px',
        borderRadius: '8px',
        color: '#fff',
        fontSize: '14px',
        fontWeight: '600',
        boxShadow: '0 4px 12px rgba(0,0,0,0.25)',
        transition: 'opacity 0.3s ease',
      });
      document.body.appendChild(toast);
    }
    toast.style.backgroundColor = isError ? '#d93025' : '#188038';
    toast.textContent = msg;
    toast.style.opacity = '1';
    setTimeout(() => {
      toast.style.opacity = '0';
    }, 4500);
  }

  function getDefaultReadmeTemplate() {
    return [
      '### Algorithm One-day One-solve',
      '',
      '연동 및 자동 업로드 설정 방법은 [GUIDE.md](./GUIDE.md)를 참고하세요.',
      '',
      '<br>',
      '',
      '#### 전체 풀이 기록 · 0',
      '',
      '| 날짜 | 플랫폼 | 난이도 | 문제 | 언어 |',
      '| :---: | :---: | :---: | :--- | :---: |',
      '',
      '<br>',
      '',
      `#### ${PLATFORM_BADGES.baekjoon} · 0`,
      '',
      '| 날짜 | 난이도 | 문제 | 언어 |',
      '| :---: | :---: | :--- | :---: |',
      '',
      '<br>',
      '',
      `#### ${PLATFORM_BADGES.programmers} · 0`,
      '',
      '| 날짜 | 난이도 | 문제 | 언어 |',
      '| :---: | :---: | :--- | :---: |',
      '',
      '<br>',
      '',
      `#### ${PLATFORM_BADGES.swea} · 0`,
      '',
      '| 날짜 | 난이도 | 문제 | 언어 |',
      '| :---: | :---: | :--- | :---: |',
      '',
      '<br>',
      '',
      `#### ${PLATFORM_BADGES.leetcode} · 0`,
      '',
      '| 날짜 | 난이도 | 문제 | 언어 |',
      '| :---: | :---: | :--- | :---: |',
      '',
    ].join('\n');
  }

  function insertRowIntoSection(content, sectionPrefix, newRow) {
    const lines = content.split('\n');
    const headerIdx = lines.findIndex((line) => line.startsWith(sectionPrefix));
    if (headerIdx === -1) return lines.join('\n');

    let dividerIdx = -1;
    for (let i = headerIdx + 1; i < lines.length; i++) {
      if (lines[i].startsWith('#### ')) break;
      if (lines[i].startsWith('| :---:')) {
        dividerIdx = i;
        break;
      }
    }
    if (dividerIdx === -1) return lines.join('\n');

    let endOfTableIdx = dividerIdx + 1;
    while (endOfTableIdx < lines.length && lines[endOfTableIdx].startsWith('|')) {
      if (lines[endOfTableIdx].trim() === newRow.trim()) {
        return lines.join('\n');
      }
      endOfTableIdx++;
    }

    lines.splice(dividerIdx + 1, 0, newRow);

    let rowCount = 0;
    for (let i = dividerIdx + 1; i < lines.length; i++) {
      if (lines[i].startsWith('|')) rowCount++;
      else break;
    }
    lines[headerIdx] = `${sectionPrefix} · ${rowCount}`;

    return lines.join('\n');
  }

  async function uploadSolution({ platform, level, problemId, title, language, code, problemUrl }) {
    const cfg = getConfig();
    if (!cfg.owner || !cfg.repo || !cfg.token) {
      showToast('⚠️ 저장소 또는 Token이 설정되지 않았습니다. Violentmonkey 메뉴에서 설정해주세요.', true);
      return;
    }

    const safeTitle = sanitizeName(`${problemId}. ${title}`);
    const folderPath = `${platform}/${level}/${safeTitle}`;
    const ext = getExtension(language);
    const codePath = `${folderPath}/solution.${ext}`;
    const subReadmePath = `${folderPath}/README.md`;
    const today = getTodayKST();

    const displayPlatform = formatDisplayPlatform(platform);
    const displayLevel = formatDisplayLevel(platform, level);
    const badgeMarkdown = PLATFORM_BADGES[platform] || displayPlatform;

    try {
      showToast(`⏳ GitHub 업로드 중... (${safeTitle})`);

      await putGitHubFile(codePath, code, `feat(${platform}): solve ${safeTitle}`, cfg);

      const subReadmeContent = [
        `### [${displayLevel}] ${safeTitle}`,
        '',
        `- **플랫폼:** ${displayPlatform}`,
        `- **난이도:** ${displayLevel}`,
        `- **풀이 날짜:** ${today}`,
        `- **언어:** ${language}`,
        `- **문제 링크:** [바로가기](${problemUrl})`,
      ].join('\n');

      await putGitHubFile(subReadmePath, subReadmeContent, `docs(${platform}): add README for ${safeTitle}`, cfg);

      const rootReadme = await getGitHubFile('README.md', cfg);
      let content = rootReadme ? fromBase64(rootReadme.content) : getDefaultReadmeTemplate();

      if (!content.includes(PLATFORM_BADGES.baekjoon)) {
        content = getDefaultReadmeTemplate();
      }

      const encodedFolder = folderPath.split('/').map(encodeURIComponent).join('/');
      const linkText = `[${safeTitle}](./${encodedFolder})`;

      const allTableRow = `| ${today} | ${badgeMarkdown} | ${displayLevel} | ${linkText} | ${language} |`;
      const platformTableRow = `| ${today} | ${displayLevel} | ${linkText} | ${language} |`;

      let updatedContent = insertRowIntoSection(content, '#### 전체 풀이 기록', allTableRow);
      if (PLATFORM_BADGES[platform]) {
        updatedContent = insertRowIntoSection(updatedContent, `#### ${PLATFORM_BADGES[platform]}`, platformTableRow);
      }

      if (updatedContent !== content) {
        await putGitHubFile('README.md', updatedContent.trim() + '\n', `docs: update solved list (${safeTitle})`, cfg);
      }

      showToast(`✅ GitHub 업로드 완료: ${folderPath}`);
    } catch (err) {
      console.error('[PS Uploader Error]', err);
      showToast(`❌ 업로드 실패: ${err.message}`, true);
    }
  }

  // =========================================================================
  // 1. 프로그래머스 (Programmers) 핸들러
  // =========================================================================
  if (location.hostname === 'school.programmers.co.kr') {
    let lastUploadedKey = '';

    function extractProgrammersCode() {
      const cmEl = document.querySelector('.CodeMirror');
      if (cmEl && cmEl.CodeMirror) {
        return cmEl.CodeMirror.getValue();
      }
      const textarea = document.querySelector('textarea#code');
      if (textarea) return textarea.value;
      return '';
    }

    function extractProgrammersInfo() {
      const idMatch = location.pathname.match(/lessons\/(\d+)/);
      const problemId = idMatch ? idMatch[1] : '00000';

      const titleEl =
        document.querySelector('.algorithm-title') ||
        document.querySelector('.challenge-title') ||
        document.querySelector('li.active');
      const title = titleEl ? titleEl.textContent.trim() : document.title.split('|')[0].trim();

      let level = 'lv0';
      const levelAttr = document.querySelector('[data-challenge-level]');
      if (levelAttr) {
        level = `lv${levelAttr.getAttribute('data-challenge-level')}`;
      } else {
        const breadcrumbText = document.body.innerText;
        const lvMatch = breadcrumbText.match(/Lv\.\s*(\d)/i);
        if (lvMatch) level = `lv${lvMatch[1]}`;
      }

      const langBtn =
        document.querySelector('#tour7 .btn-dark') ||
        document.querySelector('.editor-language-button') ||
        document.querySelector('button[data-toggle="dropdown"]');
      const language = langBtn ? langBtn.textContent.trim() : 'Python3';

      return { problemId, title, level, language };
    }

    const observer = new MutationObserver(() => {
      const modalTitle = document.querySelector('.modal-title');
      if (modalTitle && modalTitle.textContent.includes('정답입니다')) {
        const info = extractProgrammersInfo();
        const code = extractProgrammersCode();
        const uniqueKey = `prog_${info.problemId}_${code.length}`;

        if (code && lastUploadedKey !== uniqueKey) {
          lastUploadedKey = uniqueKey;
          uploadSolution({
            platform: 'programmers',
            level: info.level,
            problemId: info.problemId,
            title: info.title,
            language: info.language,
            code,
            problemUrl: location.href.split('?')[0],
          });
        }
      }
    });

    observer.observe(document.body, { childList: true, subtree: true });
  }

  // =========================================================================
  // 2. 백준 (BOJ) 핸들러
  // =========================================================================
  if (location.hostname === 'www.acmicpc.net') {
    if (location.pathname.startsWith('/submit/')) {
      const problemId = location.pathname.split('/')[2];
      const submitBtn = document.getElementById('submit_button');
      if (submitBtn) {
        submitBtn.addEventListener('click', () => {
          const cmEl = document.querySelector('.CodeMirror');
          const code = cmEl && cmEl.CodeMirror ? cmEl.CodeMirror.getValue() : document.getElementById('source')?.value || '';
          const langSelect = document.getElementById('language');
          const language = langSelect ? langSelect.options[langSelect.selectedIndex].text : 'Python 3';
          if (code) {
            localStorage.setItem(`boj_pending_${problemId}`, JSON.stringify({ code, language, ts: Date.now() }));
          }
        });
      }
    }

    if (location.pathname.startsWith('/status')) {
      const myUserEl = document.querySelector('.loginbar a[href^="/user/"]');
      const myUsername = myUserEl ? myUserEl.textContent.trim() : '';

      async function getBojProblemMeta(problemId) {
        try {
          const res = await request({
            method: 'GET',
            url: `https://solved.ac/api/v3/problem/show?problemId=${problemId}`,
          });
          if (res.status === 200) {
            const data = JSON.parse(res.responseText);
            const title = data.titleKo || `Problem ${problemId}`;
            const levelNum = data.level || 0;
            let tier = 'unknown';
            if (levelNum >= 1 && levelNum <= 5) tier = 'bronze';
            else if (levelNum >= 6 && levelNum <= 10) tier = 'silver';
            else if (levelNum >= 11 && levelNum <= 15) tier = 'gold';
            else if (levelNum >= 16 && levelNum <= 20) tier = 'platinum';
            else if (levelNum >= 21 && levelNum <= 25) tier = 'diamond';
            else if (levelNum >= 26 && levelNum <= 30) tier = 'ruby';
            return { title, tier };
          }
        } catch (e) {
          console.warn('solved.ac 조회 실패:', e);
        }
        return { title: `Problem ${problemId}`, tier: 'unknown' };
      }

      const checkInterval = setInterval(async () => {
        const firstRow = document.querySelector('#status-table tbody tr');
        if (!firstRow) return;

        const rowUser = firstRow.querySelector('td:nth-child(2)')?.textContent.trim();
        const resultCell = firstRow.querySelector('.result-text');
        const problemLink = firstRow.querySelector('a[href^="/problem/"]');
        const solutionId = firstRow.querySelector('td:nth-child(1)')?.textContent.trim();

        if (!resultCell || !problemLink || (myUsername && rowUser !== myUsername)) return;

        const resultText = resultCell.textContent.trim();
        if (resultText.includes('맞았습니다')) {
          clearInterval(checkInterval);

          const uploadedSolutions = JSON.parse(localStorage.getItem('boj_uploaded_ids') || '[]');
          if (uploadedSolutions.includes(solutionId)) return;

          const problemId = problemLink.textContent.trim();
          const pendingRaw = localStorage.getItem(`boj_pending_${problemId}`);
          if (!pendingRaw) return;

          const { code, language } = JSON.parse(pendingRaw);
          uploadedSolutions.push(solutionId);
          localStorage.setItem('boj_uploaded_ids', JSON.stringify(uploadedSolutions.slice(-100)));
          localStorage.removeItem(`boj_pending_${problemId}`);

          const meta = await getBojProblemMeta(problemId);
          await uploadSolution({
            platform: 'baekjoon',
            level: meta.tier,
            problemId,
            title: meta.title,
            language,
            code,
            problemUrl: `https://www.acmicpc.net/problem/${problemId}`,
          });
        }
      }, 1500);
    }
  }
})();