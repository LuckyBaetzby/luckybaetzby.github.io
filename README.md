# 배정우의 매일 정보 노트

매일 아침 8개 카테고리에서 한 편씩, 실제 공고·기사를 확인해 정리하는 무료 공개 정적 사이트(GitHub Pages).

- 라이브 주소: https://luckybaetzby.github.io/
- 저장소: https://github.com/LuckyBaetzby/luckybaetzby.github.io (public)
- 배포: `main` 브랜치 루트(`/`) → GitHub Pages 자동 배포

## 8개 카테고리와 폴더 구조

| `categorySlug` | 카테고리 | 폴더 |
| --- | --- | --- |
| `auto` | 자동차·전기차·보조금 | `posts/auto/` (첫 글 `posts/2026-12-24-byd-dolphin-10k.html`은 기존 URL 호환 유지) |
| `jobs` | 일자리·채용 | `posts/jobs/` |
| `benefits` | 지원금·복지 | `posts/benefits/` |
| `realestate` | 부동산·청약 | `posts/realestate/` |
| `food` | 맛집·할인 | `posts/food/` |
| `outing` | 나들이·행사 | `posts/outing/` |
| `parenting` | 육아·교육 | `posts/parenting/` |
| `life` | 생활정보 | `posts/life/` |

```
.
├── index.html                홈 (카테고리 필터 탭·카드·소개·상담 CTA·푸터) — build.py가 생성
├── posts/
│   ├── 2026-12-24-byd-dolphin-10k.html   기존 URL 유지 (auto 카테고리)
│   └── {categorySlug}/{YYYY-MM-DD}-{slug}.html
├── styles.css                공통 스타일 (라이트/다크 자동, 모바일 최적화)
├── posts.json                ★ 사이트 정보·카테고리 목록·글 메타데이터 (단일 원본)
├── sitemap.xml               검색엔진 사이트맵 — build.py가 생성
├── robots.txt                수집 허용 + sitemap 위치
├── tools/build.py            posts.json → index.html · sitemap.xml 생성
└── README.md
```

## 매일 08:15 자동 발행 방법 (루틴용)

1. **새 글 HTML 작성** — `posts/{categorySlug}/{YYYY-MM-DD}-{slug}.html` 로 저장.
   - 카테고리 폴더가 `posts/` 바로 아래면 CSS 경로는 `../styles.css`, `posts/{categorySlug}/` 안이면 `../../styles.css`.
   - 기존 글을 복사해 `<title>`, `<meta name="description">`, `<link rel="canonical">`, Open Graph, `article:section`(카테고리명), `article:tag`,
     JSON-LD `Article`(headline·datePublished·dateModified·articleSection·keywords·mainEntityOfPage), `BreadcrumbList`(홈 › 카테고리 `#cat-{slug}` › 글 제목),
     `<h1>`, 본문, 출처 목록을 바꾼다.
   - **주의**: 공개 웹페이지다. 전화번호는 상담 CTA(`010-9156-0095`) 외의 개인정보는 절대 넣지 않는다.
2. **`posts.json` 맨 앞에 메타데이터 추가** — `slug`, `title`, `description`, `date`, `dateModified`,
   `category`(표시 이름), `categorySlug`, `readingTime`, `tags`, `url`(`posts/{categorySlug}/{파일명}.html`), `excerpt`, `sources`.
3. **빌드** — 사이트 폴더에서 `python3 tools/build.py`
   → `index.html`(카테고리 필터 탭 + 카드)과 `sitemap.xml`이 자동 갱신된다.
4. **커밋·푸시**
   ```bash
   git pull --rebase origin main
   git add -A
   git commit -m "post: {YYYY-MM-DD} 8개 카테고리 일일 발행"
   git push origin main
   ```
   GitHub Pages가 1~2분 안에 자동 재배포한다.

## 자주 손보는 곳

- **상담 문의 링크**: `tools/build.py` 상단의 `CONTACT_URL`, `CONTACT_LABEL` 수정 후 재빌드.
- **카테고리 추가·변경**: `posts.json`의 `categories` 배열에 `{slug, name, desc}` 추가 후 재빌드 (홈 탭·카드·소개 자동 반영).
- **광고(애드센스)**: `tools/build.py`의 `ad-slot` 주석 위치, 각 글의 `ad-slot` 주석 위치에 코드 삽입.
- **소개 문구·주제 칩**: `tools/build.py`의 홈 템플릿에서 수정.

## SEO 체크리스트 (모든 HTML에 적용됨)

- `<meta name="description">`, `<link rel="canonical">`, Open Graph(`og:title`/`og:description`/`og:type`/`og:url`)
- 글 페이지 JSON-LD `Article`(headline·datePublished·dateModified·articleSection·author·publisher·mainEntityOfPage) + `BreadcrumbList`
- 시맨틱 HTML(`header`, `nav`, `main`, `article`, `h1`, `h2`, `footer`)
- `sitemap.xml`, `robots.txt`, 모바일 반응형, 라이트/다크 대응

## 배포 후 할 일 (사람 확인)

1. Google Search Console(https://search.google.com/search-console)에 `https://luckybaetzby.github.io/` 속성 추가
2. `sitemap.xml` 제출 → 색인 요청
3. 필요하면 네이버 서치어드바이저에도 사이트·사이트맵 등록
