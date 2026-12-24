#!/usr/bin/env python3
"""배정우의 EV·수입차 노트 — 정적 사이트 빌드 스크립트

posts.json 을 단일 원본으로 사용해 index.html 과 sitemap.xml 을 다시 만든다.

사용법 (사이트 폴더에서):
    python3 tools/build.py

새 글 발행 순서 (매일 08:15 자동 발행 루틴용):
    1) posts/YYYY-MM-DD-slug.html 파일을 작성한다. (기존 글 HTML을 복사해 본문만 교체)
    2) posts.json 의 "posts" 배열 맨 앞에 새 글 메타데이터를 추가한다.
    3) python3 tools/build.py  → index.html, sitemap.xml 갱신
    4) git add -A && git commit -m "post: ..." && git push
"""

from __future__ import annotations

import html
import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POSTS_JSON = ROOT / "posts.json"

# 추후 상담 문의 링크(카카오톡 오픈채팅·네이버 폼·전화번호 등)가 정해지면
# 아래 CONTACT_URL 과 CONTACT_LABEL 만 바꾸면 홈/글 페이지 CTA에 반영된다.
CONTACT_URL = "tel:010-9156-0095"
CONTACT_LABEL = "전화 010-9156-0095"
SMS_URL = "sms:010-9156-0095"
SMS_LABEL = "문자 문의"


def esc(s: str) -> str:
    return html.escape(s or "", quote=True)


def iso_date(s: str) -> str:
    return (s or "")[:10]


def fmt_date(s: str) -> str:
    d = iso_date(s)
    try:
        y, m, dd = d.split("-")
        return f"{int(y)}년 {int(m)}월 {int(dd)}일"
    except Exception:
        return d


def load_data() -> dict:
    with POSTS_JSON.open(encoding="utf-8") as f:
        return json.load(f)


def sorted_posts(posts: list[dict]) -> list[dict]:
    return sorted(posts, key=lambda p: (iso_date(p.get("date", "")), p.get("slug", "")), reverse=True)


def render_card(post: dict, featured: bool = False) -> str:
    tags = "".join(f'<span class="tag">#{esc(t)}</span>' for t in post.get("tags", []))
    title_tag = "h2" if featured else "h3"
    cls = "post-card featured" if featured else "post-card"
    return f"""
      <a class="{cls}" href="/{esc(post['url'])}">
        <div class="meta"><span class="date"><time datetime="{esc(iso_date(post['date']))}">{esc(fmt_date(post['date']))}</time></span><span>·</span><span>{esc(post.get('category', '칼럼'))}</span><span>·</span><span>{esc(post.get('readingTime', '5분'))}</span></div>
        <{title_tag}>{esc(post['title'])}</{title_tag}>
        <p class="excerpt">{esc(post.get('excerpt') or post.get('description', ''))}</p>
        <div class="tag-row">{tags}</div>
        <span class="read-more">글 읽기 →</span>
      </a>"""


def build_index(data: dict) -> str:
    site = data["site"]
    posts = sorted_posts(data.get("posts", []))
    cards = ""
    if posts:
        cards += render_card(posts[0], featured=True)
        for p in posts[1:]:
            cards += render_card(p, featured=False)

    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebSite",
                "@id": site["url"] + "#website",
                "url": site["url"],
                "name": site["name"],
                "description": site["description"],
                "inLanguage": "ko-KR",
                "publisher": {"@type": "Organization", "name": site["name"], "url": site["url"]},
            },
            {
                "@type": "Blog",
                "@id": site["url"] + "#blog",
                "url": site["url"],
                "name": site["name"],
                "description": site["description"],
                "inLanguage": "ko-KR",
                "author": {"@type": "Person", "name": site["author"], "url": site["url"]},
                "blogPost": [
                    {
                        "@type": "BlogPosting",
                        "headline": p["title"],
                        "url": site["url"] + p["url"],
                        "datePublished": iso_date(p["date"]),
                        "dateModified": iso_date(p.get("dateModified", p["date"])),
                    }
                    for p in posts
                ],
            },
        ],
    }
    jsonld = json.dumps(ld, ensure_ascii=False)

    page_title = f"{site['name']} — {site['tagline']}"

    return f"""<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(page_title)}</title>
  <meta name="description" content="{esc(site['description'])}">
  <link rel="canonical" href="{esc(site['url'])}">
  <meta name="robots" content="index, follow, max-image-preview:large">
  <meta name="author" content="{esc(site['author'])}">
  <meta name="theme-color" content="#0b57d0" media="(prefers-color-scheme: light)">
  <meta name="theme-color" content="#0e1116" media="(prefers-color-scheme: dark)">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="{esc(site['name'])}">
  <meta property="og:title" content="{esc(page_title)}">
  <meta property="og:description" content="{esc(site['description'])}">
  <meta property="og:url" content="{esc(site['url'])}">
  <meta property="og:locale" content="ko_KR">
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="{esc(page_title)}">
  <meta name="twitter:description" content="{esc(site['description'])}">
  <link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
  <link rel="stylesheet" href="styles.css">
  <script type="application/ld+json">{jsonld}</script>
</head>
<body>
  <header class="site-header">
    <div class="container">
      <a class="brand" href="index.html"><span class="brand-mark" aria-hidden="true">E</span>{esc(site['name'])}</a>
      <nav class="site-nav" aria-label="주요 메뉴">
        <a href="#posts">최신 글</a>
        <a href="#about">소개</a>
        <a href="#contact">문의</a>
      </nav>
    </div>
  </header>

  <main>
    <section class="hero">
      <div class="container">
        <p class="eyebrow">Daily EV &amp; Import Car Note</p>
        <h1>{esc(site['name'])}</h1>
        <p class="tagline">{esc(site['tagline'])}</p>
        <p class="hero-note">매일 아침 08:15, 어제의 숫자와 오늘의 이슈를 정리해 올립니다.</p>
        <div class="hero-chips" aria-label="주요 주제">
          <span class="chip">BYD</span><span class="chip">볼보</span><span class="chip">테슬라</span><span class="chip">전기차 보조금</span><span class="chip">신차·프로모션</span><span class="chip">수입차 시장</span>
        </div>
      </div>
    </section>

    <section class="section" id="posts">
      <div class="container">
        <div class="section-head">
          <h2>최신 글</h2>
          <span class="section-note">총 {len(posts)}편</span>
        </div>
        <div class="post-grid">{cards}
        </div>
      </div>
    </section>

    <!-- 광고 슬롯(추후): 애드센스 승인 후 이 주석을 지우고 <div class="container ad-slot"> ... </div> 안에 광고 코드를 넣으면 홈에 표시됩니다. -->

    <section class="section" id="about">
      <div class="container">
        <div class="section-head"><h2>소개</h2></div>
        <div class="about-grid">
          <div>
            <p><strong>{esc(site['name'])}</strong>는 국내외 전기차·수입차 시장에서 나오는 신차 소식, 보조금·세제 변화, 프로모션, 그리고 판매 순위표의 숫자를 매일 아침 한 편의 글로 정리하는 공간입니다.</p>
            <p>발표된 수치와 공식 자료를 기준으로 쓰고, 확인되지 않은 내용은 확인되지 않았다고 밝힙니다. 전시장 현장에서 고객을 만나며 듣는 질문들도 함께 다룹니다.</p>
          </div>
          <ul class="about-points">
            <li><strong>숫자로 읽는 시장</strong>등록 대수·점유율·가격표를 원문 출처와 함께 정리합니다.</li>
            <li><strong>매일 아침 갱신</strong>지난 24~48시간의 전기차·수입차 이슈를 빠짐없이 훑습니다.</li>
            <li><strong>현장의 시선</strong>구매자와 상담 현장에서 실제로 많이 나오는 질문을 엮습니다.</li>
          </ul>
        </div>
      </div>
    </section>

    <section class="section" id="contact">
      <div class="container">
        <!-- TODO(상담 문의 링크): 카카오톡 오픈채팅·네이버 폼·전화번호 등 실제 연락처가 정해지면
             tools/build.py 의 CONTACT_URL / CONTACT_LABEL 을 바꾸고 다시 빌드하세요. -->
        <div class="cta-box">
          <div>
            <h2>차량 상담 · 제휴 문의</h2>
            <p>전기차 보조금, 신차 출고 견적, 시승 관련 문의는 편하게 전화나 문자로 연락 주세요.</p>
          </div>
          <div style="display:flex;gap:10px;flex-wrap:wrap;">
            <a class="btn btn-primary" href="{esc(CONTACT_URL)}">{esc(CONTACT_LABEL)}</a>
            <a class="btn" style="border:1px solid var(--border);background:var(--surface);color:var(--text);" href="{esc(SMS_URL)}">{esc(SMS_LABEL)}</a>
          </div>
        </div>
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <div class="container footer-inner">
      <p>© {date.today().year} {esc(site['name'])} · 개인적인 시장 정리이며 인용한 수치는 원문 출처를 기준으로 합니다.</p>
      <nav aria-label="바닥글 메뉴">
        <a href="index.html">홈</a>
        <a href="sitemap.xml">사이트맵</a>
      </nav>
    </div>
  </footer>
</body>
</html>
"""


def build_sitemap(data: dict) -> str:
    site = data["site"]
    base = site["url"]
    posts = sorted_posts(data.get("posts", []))
    urls = [
        f"""  <url>
    <loc>{esc(base)}</loc>
    <lastmod>{esc(max([iso_date(p.get('dateModified', p['date'])) for p in posts] or [date.today().isoformat()]))}</lastmod>
    <changefreq>daily</changefreq>
    <priority>1.0</priority>
  </url>"""
    ]
    for p in posts:
        urls.append(
            f"""  <url>
    <loc>{esc(base + p['url'])}</loc>
    <lastmod>{esc(iso_date(p.get('dateModified', p['date'])))}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.8</priority>
  </url>"""
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls)
        + "\n</urlset>\n"
    )


def main() -> None:
    data = load_data()
    (ROOT / "index.html").write_text(build_index(data), encoding="utf-8")
    (ROOT / "sitemap.xml").write_text(build_sitemap(data), encoding="utf-8")
    n = len(data.get("posts", []))
    print(f"built index.html + sitemap.xml ({n} posts)")


if __name__ == "__main__":
    main()
