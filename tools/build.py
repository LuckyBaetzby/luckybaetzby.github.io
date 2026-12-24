#!/usr/bin/env python3
"""배정우의 매일 정보 노트 — 정적 사이트 빌드 스크립트

posts.json 을 단일 원본으로 사용해 index.html 과 sitemap.xml 을 다시 만든다.
(홈에는 8개 카테고리 필터 탭이 들어간다 — 바닐라 JS로 해당 카테고리 글만 보여 준다.)

사용법 (사이트 폴더에서):
    python3 tools/build.py

새 글 발행 순서 (매일 08:15 자동 발행 루틴용):
    1) posts/{categorySlug}/{YYYY-MM-DD}-{slug}.html 파일을 작성한다.
       (글 페이지의 카테고리 폴더가 posts/ 바로 아래면 CSS 경로는 ../styles.css,
        posts/{categorySlug}/ 안이면 ../../styles.css)
    2) posts.json 의 "posts" 배열 맨 앞에 새 글 메타데이터를 추가한다.
       (category, categorySlug, date, url, tags, excerpt, sources 포함)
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

# posts.json 에 categories 가 없을 때만 쓰는 기본값
DEFAULT_CATEGORIES = [
    {"slug": "auto", "name": "자동차·전기차·보조금", "desc": "신차·전기차·보조금·프로모션·시장 수치"},
    {"slug": "jobs", "name": "일자리·채용", "desc": "전북·용인·수원과 전국 공공일자리·주요 채용 공고"},
    {"slug": "benefits", "name": "지원금·복지", "desc": "지금 신청할 수 있는 정부·지자체 지원금과 혜택"},
    {"slug": "realestate", "name": "부동산·청약", "desc": "최신 청약·공공분양·부동산 정책과 제도"},
    {"slug": "food", "name": "맛집·할인", "desc": "연말·계절 외식·프랜차이즈·배달앱 할인 정보"},
    {"slug": "outing", "name": "나들이·행사", "desc": "계절 축제·전시·공연·지역 나들이 코스"},
    {"slug": "parenting", "name": "육아·교육", "desc": "육아·보육·교육 지원제도와 장학·행사 정보"},
    {"slug": "life", "name": "생활정보", "desc": "절세·연말정산·서비스 종료·기한 마감 등 실생활 정보"},
]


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


def get_categories(data: dict) -> list[dict]:
    cats = data.get("categories") or DEFAULT_CATEGORIES
    return [c for c in cats if c.get("slug") and c.get("name")]


def post_category_slug(post: dict) -> str:
    slug = post.get("categorySlug")
    if slug:
        return slug
    return "auto"


def sorted_posts(posts: list[dict]) -> list[dict]:
    return sorted(posts, key=lambda p: (iso_date(p.get("date", "")), p.get("slug", "")), reverse=True)


def render_card(post: dict, featured: bool = False) -> str:
    tags = "".join(f'<span class="tag">#{esc(t)}</span>' for t in post.get("tags", []))
    title_tag = "h2" if featured else "h3"
    cls = "post-card featured" if featured else "post-card"
    cat_slug = post_category_slug(post)
    return f"""
      <a class="{cls}" href="/{esc(post['url'])}" data-cat="{esc(cat_slug)}">
        <div class="meta"><span class="date"><time datetime="{esc(iso_date(post['date']))}">{esc(fmt_date(post['date']))}</time></span><span>·</span><span class="cat-label">{esc(post.get('category', '생활정보'))}</span><span>·</span><span>{esc(post.get('readingTime', '5분'))}</span></div>
        <{title_tag}>{esc(post['title'])}</{title_tag}>
        <p class="excerpt">{esc(post.get('excerpt') or post.get('description', ''))}</p>
        <div class="tag-row">{tags}</div>
        <span class="read-more">글 읽기 →</span>
      </a>"""


def render_tabs(categories: list[dict], posts: list[dict]) -> str:
    counts: dict[str, int] = {}
    for p in posts:
        slug = post_category_slug(p)
        counts[slug] = counts.get(slug, 0) + 1
    out = [
        f'<button type="button" class="cat-tab is-active" role="tab" aria-selected="true" data-filter="all">전체 <span class="cat-count">{len(posts)}</span></button>'
    ]
    for c in categories:
        slug = c["slug"]
        out.append(
            f'<button type="button" class="cat-tab" role="tab" aria-selected="false" data-filter="{esc(slug)}">{esc(c["name"])} <span class="cat-count">{counts.get(slug, 0)}</span></button>'
        )
    return "\n        ".join(out)


def build_index(data: dict) -> str:
    site = data["site"]
    categories = get_categories(data)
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
                        "articleSection": p.get("category", ""),
                        "keywords": ", ".join(p.get("tags", [])),
                    }
                    for p in posts
                ],
            },
        ],
    }
    jsonld = json.dumps(ld, ensure_ascii=False)

    page_title = f"{site['name']} — {site['tagline']}"

    hero_chips = "".join(f'<span class="chip">{esc(c["name"])}</span>' for c in categories)

    about_points = "".join(
        f'<li><strong>{esc(c["name"])}</strong>{esc(c.get("desc", ""))}</li>' for c in categories
    )

    tabs = render_tabs(categories, posts)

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
      <a class="brand" href="index.html"><span class="brand-mark" aria-hidden="true">N</span>{esc(site['name'])}</a>
      <nav class="site-nav" aria-label="주요 메뉴">
        <a href="#posts">최신 글</a>
        <a href="#categories">카테고리</a>
        <a href="#about">소개</a>
        <a href="#contact">문의</a>
      </nav>
    </div>
  </header>

  <main>
    <section class="hero">
      <div class="container">
        <p class="eyebrow">Daily Life &amp; Car Info Note · 8 Categories</p>
        <h1>{esc(site['name'])}</h1>
        <p class="tagline">{esc(site['tagline'])}</p>
        <p class="hero-note">매일 아침 08:15, 8개 카테고리에서 한 편씩 — 공식 공고와 기사로 확인한 정보만 정리해 올립니다.</p>
        <div class="hero-chips" aria-label="주요 주제">
          {hero_chips}
        </div>
      </div>
    </section>

    <section class="section" id="categories">
      <div class="container">
        <div class="section-head">
          <h2>카테고리</h2>
          <span class="section-note">탭을 누르면 해당 카테고리 글만 보여요</span>
        </div>
        <div class="category-cards">
          {''.join(f'<a class="category-card" href="#cat-{esc(c["slug"])}" data-cat-link="{esc(c["slug"])}"><strong>{esc(c["name"])}</strong><span>{esc(c.get("desc", ""))}</span></a>' for c in categories)}
        </div>
      </div>
    </section>

    <section class="section" id="posts">
      <div class="container">
        <div class="section-head">
          <h2>최신 글</h2>
          <span class="section-note" id="post-count" data-all="총 {len(posts)}편">총 {len(posts)}편</span>
        </div>
        <div class="category-tabs" role="tablist" aria-label="카테고리 필터">
        {tabs}
        </div>
        <div class="post-grid" id="post-grid">{cards}
        </div>
        <p class="empty-state" id="empty-state" hidden>이 카테고리에는 아직 글이 없어요. 곧 새 글이 올라옵니다.</p>
      </div>
    </section>

    <!-- 광고 슬롯(추후): 애드센스 승인 후 이 주석을 지우고 <div class="container ad-slot"> ... </div> 안에 광고 코드를 넣으면 홈에 표시됩니다. -->

    <section class="section" id="about">
      <div class="container">
        <div class="section-head"><h2>소개</h2></div>
        <div class="about-grid">
          <div>
            <p><strong>{esc(site['name'])}</strong>는 자동차·전기차·보조금부터 일자리, 지원금, 부동산·청약, 맛집·할인, 나들이·행사, 육아·교육, 생활정보까지 8개 카테고리로 매일 아침 한 편씩 정리하는 공간입니다.</p>
            <p>공식 공고와 기사 원문을 기준으로 쓰고, 확인되지 않은 내용은 확인되지 않았다고 밝힙니다. 마감 기한이 있는 정보는 날짜와 조건을 함께 적습니다.</p>
          </div>
          <ul class="about-points">
            {about_points}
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
      <p>© {date.today().year} {esc(site['name'])} · 개인적인 정보 정리이며 인용한 수치·일정은 원문 출처를 기준으로 합니다.</p>
      <nav aria-label="바닥글 메뉴">
        <a href="index.html">홈</a>
        <a href="sitemap.xml">사이트맵</a>
      </nav>
    </div>
  </footer>

  <script>
  (function () {{
    var tabs = Array.prototype.slice.call(document.querySelectorAll('.cat-tab'));
    var cards = Array.prototype.slice.call(document.querySelectorAll('#post-grid .post-card'));
    var countEl = document.getElementById('post-count');
    var emptyEl = document.getElementById('empty-state');
    var allLabel = countEl ? countEl.getAttribute('data-all') : '';

    function apply(cat) {{
      var allowed = tabs.some(function (t) {{ return t.getAttribute('data-filter') === cat; }});
      if (!allowed) cat = 'all';
      var shown = 0;
      cards.forEach(function (card) {{
        var match = (cat === 'all' || card.getAttribute('data-cat') === cat);
        if (match) {{ card.removeAttribute('hidden'); shown++; }}
        else {{ card.setAttribute('hidden', ''); }}
      }});
      tabs.forEach(function (t) {{
        var active = t.getAttribute('data-filter') === cat;
        t.classList.toggle('is-active', active);
        t.setAttribute('aria-selected', active ? 'true' : 'false');
      }});
      if (countEl) countEl.textContent = (cat === 'all') ? allLabel : ('총 ' + shown + '편');
      if (emptyEl) emptyEl.hidden = shown !== 0;
    }}

    function fromHash() {{
      var m = (location.hash || '').match(/^#cat-([a-z0-9-]+)$/);
      return m ? m[1] : 'all';
    }}

    tabs.forEach(function (t) {{
      t.addEventListener('click', function () {{
        var cat = t.getAttribute('data-filter');
        apply(cat);
        if (cat === 'all') history.replaceState(null, '', location.pathname + location.search);
        else history.replaceState(null, '', '#cat-' + cat);
      }});
    }});

    Array.prototype.forEach.call(document.querySelectorAll('[data-cat-link]'), function (a) {{
      a.addEventListener('click', function () {{
        apply(a.getAttribute('data-cat-link'));
        var posts = document.getElementById('posts');
        if (posts && posts.scrollIntoView) posts.scrollIntoView({{ behavior: 'smooth', block: 'start' }});
      }});
    }});

    window.addEventListener('hashchange', function () {{ apply(fromHash()); }});
    apply(fromHash());
  }})();
  </script>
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
    c = len(get_categories(data))
    print(f"built index.html + sitemap.xml ({n} posts, {c} categories)")


if __name__ == "__main__":
    main()
