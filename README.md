# 배정우의 EV·수입차 노트

매일 아침 정리하는 국내외 전기차·수입차 신차·보조금·시장 리포트 — 무료 공개 정적 사이트(GitHub Pages).

- 라이브 주소: https://luckybaetzby.github.io/
- 저장소: https://github.com/LuckyBaetzby/luckybaetzby.github.io (public)
- 배포: `main` 브랜치 루트(`/`) → GitHub Pages 자동 배포

## 폴더 구조

```
.
├── index.html                          홈 (헤더·최신 글 카드·소개·상담 문의 CTA·푸터) — build.py가 생성
├── posts/
│   └── 2026-12-24-byd-dolphin-10k.html 첫 글 (정식 발행본)
├── styles.css                          공통 스타일 (라이트/다크 자동, 모바일 최적화)
├── posts.json                          ★ 글 메타데이터 목록 (단일 원본)
├── sitemap.xml                         검색엔진 사이트맵 — build.py가 생성
├── robots.txt                          수집 허용 + sitemap 위치
├── tools/
│   └── build.py                        posts.json → index.html · sitemap.xml 생성
└── README.md
```

## 매일 08:15 자동 발행 방법 (루틴용)

1. **새 글 HTML 작성** — `posts/{YYYY-MM-DD}-{slug}.html` 로 저장.
   기존 글 `posts/2026-12-24-byd-dolphin-10k.html`을 복사해 아래만 바꾸면 된다.
   - `<title>`, `<meta name="description">`, `<link rel="canonical">`
   - Open Graph(`og:title`, `og:description`, `og:url`, `article:published_time` 등), `article:tag`
   - JSON-LD `Article`의 `headline`, `description`, `datePublished`/`dateModified`, `keywords`, `mainEntityOfPage.@id`
   - BreadcrumbList의 2번 항목
   - `<h1>`, 리드/본문, 출처 목록
   - **주의**: 민감한 개인정보(주민등록·전과·자택 상세주소·전화번호 등) 금지. 공개 웹페이지다.
2. **`posts.json` 맨 앞에 메타데이터 추가** — `slug`, `title`, `description`, `date`,
   `dateModified`, `category`, `readingTime`, `tags`, `url`, `excerpt`, `sources`.
3. **빌드** — 사이트 폴더에서 `python3 tools/build.py`
   → `index.html`(최신 글 카드)과 `sitemap.xml`이 자동 갱신된다.
4. **커밋·푸시**
   ```bash
   git add -A
   git commit -m "post: {YYYY-MM-DD} {제목}"
   git push origin main
   ```
   GitHub Pages가 1~2분 안에 자동 재배포한다.

## 자주 손보는 곳

- **상담 문의 링크**: `tools/build.py` 상단의 `CONTACT_URL`, `CONTACT_LABEL` 수정 후 재빌드.
- **광고(애드센스)**: `tools/build.py`의 `ad-slot` 주석 위치, 각 글의 `ad-slot` 주석 위치에 코드 삽입.
- **소개 문구·주제 칩**: `tools/build.py`의 홈 템플릿에서 수정.

## SEO 체크리스트 (모든 HTML에 적용됨)

- `<meta name="description">`, `<link rel="canonical">`, Open Graph(`og:title`/`og:description`/`og:type`/`og:url`)
- 글 페이지 JSON-LD `Article`(headline·datePublished·dateModified·author·publisher·mainEntityOfPage) + `BreadcrumbList`
- 시맨틱 HTML(`header`, `nav`, `main`, `article`, `h1`, `h2`, `footer`)
- `sitemap.xml`, `robots.txt`, 모바일 반응형, 라이트/다크 대응

## 배포 후 할 일 (사람 확인)

1. Google Search Console(https://search.google.com/search-console)에 `https://luckybaetzby.github.io/` 속성 추가
2. `sitemap.xml` 제출 → 색인 요청
3. 필요하면 네이버 서치어드바이저에도 사이트·사이트맵 등록
