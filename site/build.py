#!/usr/bin/env python3
"""
Build GitHub Pages site from the repository's Markdown files.

Nguyên tắc: KHÔNG sửa file .md gốc. Toàn bộ layout, menu và style được
sinh ra ở đây, nên các file markdown vẫn đọc bình thường trên GitHub.

    python3 site/build.py [thư mục đích]     (mặc định: _site)
"""

import os
import re
import shutil
import sys
import unicodedata

import markdown

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(ROOT, "_site")

SITE_TITLE = "Palletizing Robot Cell"
SITE_SUB = "Nachi MZ07 · Conveyor · Mitsubishi RV-4FR-R-SH · HMI GOT1000"

# (đường dẫn md, nhãn trên menu, nhóm)
NAV = [
    ("README.md",                            "Tổng quan",                     "Bắt đầu"),
    ("README_EN.md",                         "English version",               "Bắt đầu"),
    ("docs/01-system-overview.md",           "01 · Kiến trúc hệ thống",       "Tài liệu"),
    ("docs/02-hardware.md",                  "02 · Phần cứng",                "Tài liệu"),
    ("docs/03-io-mapping.md",                "03 · Bảng ánh xạ I/O",          "Tài liệu"),
    ("docs/04-sequence-and-interlocks.md",   "04 · Trình tự & interlock",     "Tài liệu"),
    ("docs/05-hmi-design.md",                "05 · Thiết kế HMI",             "Tài liệu"),
    ("docs/06-palletizing-pattern.md",       "06 · Thuật toán xếp pallet",    "Tài liệu"),
    ("docs/07-plc-ladder.md",                "07 · Ladder PLC",               "Tài liệu"),
    ("plc/README.md",                        "PLC Q00UJCPU",                  "Chương trình"),
    ("robot-nachi/README.md",                "Robot Nachi MZ07",              "Chương trình"),
    ("robot-mitsubishi/README.md",           "Robot Mitsubishi RV-4FR",       "Chương trình"),
    ("hmi/README.md",                        "HMI GOT1000",                   "Chương trình"),
    ("reference/README.md",                  "Nguồn tư liệu",                 "Chương trình"),
]

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".gif", ".svg", ".webp"}
VIDEO_EXT = {".mp4", ".webm", ".ogv"}
CODE_EXT = {".il", ".prg", ".job"}
EXTRA_FILES = ["LICENSE"]          # file gốc được link tới từ markdown


# ----------------------------------------------------------------------------
# Ánh xạ đường dẫn
# ----------------------------------------------------------------------------
def html_path(md_rel):
    """README.md ở gốc -> index.html; còn lại giữ nguyên vị trí, đổi đuôi."""
    if md_rel == "README.md":
        return "index.html"
    return md_rel[:-3] + ".html"


def rel_link(from_html, to_html):
    d = os.path.dirname(from_html) or "."
    return os.path.relpath(to_html, d).replace(os.sep, "/")


# ----------------------------------------------------------------------------
# Slug giống hệt GitHub để link neo (#anchor) hoạt động y như trên GitHub
# ----------------------------------------------------------------------------
def gh_slug(text):
    text = re.sub(r"<[^>]+>", "", text)
    text = text.strip().lower()
    out = []
    for ch in text:
        if ch in " \t":
            out.append("-")
            continue
        cat = unicodedata.category(ch)
        if ch == "-" or cat[0] in "LN" or cat == "Mn":
            out.append(ch)
    return "".join(out)


def add_heading_ids(html):
    def repl(m):
        level, attrs, inner = m.group(1), m.group(2), m.group(3)
        slug = gh_slug(inner)
        return (f'<h{level}{attrs} id="{slug}">'
                f'<a class="anchor" href="#{slug}" aria-hidden="true">#</a>{inner}</h{level}>')
    return re.sub(r"<h([1-6])([^>]*)>(.*?)</h\1>", repl, html, flags=re.S)


# ----------------------------------------------------------------------------
# Viết lại link nội bộ .md -> .html
# ----------------------------------------------------------------------------
def rewrite_links(html, md_rel):
    src_dir = os.path.dirname(md_rel)
    cur_html = html_path(md_rel)

    def repl(m):
        pre, target, post = m.group(1), m.group(2), m.group(3)
        if re.match(r"^(https?:|mailto:|#|/)", target):
            return m.group(0)
        path, sep, anchor = target.partition("#")
        if not path:
            return m.group(0)
        tgt_rel = os.path.normpath(os.path.join(src_dir, path)).replace(os.sep, "/")
        if tgt_rel.endswith(".md"):
            new = rel_link(cur_html, html_path(tgt_rel))
            return f"{pre}{new}{sep}{anchor}{post}"
        return m.group(0)

    return re.sub(r'(href=")([^"]+)(")', repl, html)


# ----------------------------------------------------------------------------
# Khối mermaid: <pre><code class="language-mermaid"> -> <pre class="mermaid">
# ----------------------------------------------------------------------------
def fix_mermaid(html):
    return re.sub(
        r'<pre><code class="language-mermaid">(.*?)</code></pre>',
        r'<pre class="mermaid">\1</pre>',
        html, flags=re.S,
    )


def embed_videos(html):
    """[![poster](anh.jpg)](phim.mp4)  ->  trình phát <video> thật trên website.

    Giữ nguyên markdown gốc: trên GitHub nó vẫn là ảnh bấm được (GitHub không
    cho phép thẻ <video> trong README), còn trên website thì thành video player.
    """
    pattern = re.compile(
        r'<a href="([^"]+\.(?:mp4|webm|ogv))">\s*<img alt="([^"]*)" src="([^"]+)"\s*/?>\s*</a>',
        re.I)

    def repl(m):
        src, alt, poster = m.group(1), m.group(2), m.group(3)
        ext = os.path.splitext(src)[1].lower().lstrip(".")
        mime = {"mp4": "video/mp4", "webm": "video/webm", "ogv": "video/ogg"}.get(ext, "video/mp4")
        return (f'<video controls preload="none" poster="{poster}" playsinline>'
                f'<source src="{src}" type="{mime}">'
                f'<a href="{src}">{alt}</a></video>')

    return pattern.sub(repl, html)


def wrap_tables(html):
    """Bọc bảng trong div cuộn ngang để bảng rộng không phá vỡ layout."""
    return re.sub(r"(<table>.*?</table>)",
                  r'<div class="table-wrap">\1</div>', html, flags=re.S)


# ----------------------------------------------------------------------------
# Menu điều hướng
# ----------------------------------------------------------------------------
def build_nav(cur_md):
    groups, order = {}, []
    for md_rel, label, group in NAV:
        if not os.path.exists(os.path.join(ROOT, md_rel)):
            continue
        if group not in groups:
            groups[group] = []
            order.append(group)
        groups[group].append((md_rel, label))

    cur_html = html_path(cur_md)
    parts = []
    for group in order:
        parts.append(f'<div class="nav-group">{group}</div><ul>')
        for md_rel, label in groups[group]:
            href = rel_link(cur_html, html_path(md_rel))
            cls = ' class="active"' if md_rel == cur_md else ""
            parts.append(f'<li><a href="{href}"{cls}>{label}</a></li>')
        parts.append("</ul>")
    return "\n".join(parts)


# ----------------------------------------------------------------------------
# Template
# ----------------------------------------------------------------------------
PAGE = """<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{sub}">
<link rel="stylesheet" href="{css}">
</head>
<body>
<a class="skip" href="#content">Bỏ qua menu</a>
<input type="checkbox" id="navtoggle" hidden>
<header class="topbar">
  <label for="navtoggle" class="burger" aria-label="Menu">☰</label>
  <a class="brand" href="{home}"><strong>{site}</strong><span>{sub}</span></a>
</header>
<div class="shell">
  <nav class="sidebar">{nav}</nav>
  <main id="content" class="content">{body}</main>
</div>
<footer class="foot">
  Tài liệu kỹ thuật hệ thống Palletizing · dựng tự động từ Markdown bằng GitHub Actions
</footer>
<script type="module">
import mermaid from 'https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs';
const dark = window.matchMedia('(prefers-color-scheme: dark)').matches;
mermaid.initialize({{
  startOnLoad: true,
  theme: dark ? 'dark' : 'default',
  securityLevel: 'loose',
  fontFamily: 'ui-sans-serif, system-ui, sans-serif'
}});
</script>
</body>
</html>
"""

CSS = """
:root{
  --bg:#ffffff; --bg-soft:#f6f7f9; --bg-code:#f2f3f5;
  --fg:#1c1f24; --fg-mute:#5b6470; --line:#e3e6ea;
  --accent:#0f62d6; --accent-soft:#e7f0ff;
  --warn-bg:#fff8e6; --warn-line:#e5b23a;
  --sidebar:270px; --maxw:860px;
}
@media (prefers-color-scheme: dark){
  :root{
    --bg:#14171c; --bg-soft:#1a1e25; --bg-code:#1e232b;
    --fg:#e6e9ee; --fg-mute:#9aa4b2; --line:#2a3038;
    --accent:#6aa6ff; --accent-soft:#1c2942;
    --warn-bg:#2b2413; --warn-line:#8a6d20;
  }
}
*{box-sizing:border-box}
html{scroll-behavior:smooth; scroll-padding-top:70px}
body{
  margin:0; background:var(--bg); color:var(--fg);
  font:16px/1.65 ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;
  -webkit-font-smoothing:antialiased;
}
a{color:var(--accent); text-decoration:none}
a:hover{text-decoration:underline}
.skip{position:absolute; left:-9999px}
.skip:focus{left:8px; top:8px; background:var(--accent); color:#fff; padding:8px 12px; border-radius:6px; z-index:99}

/* ---------- topbar ---------- */
.topbar{
  position:sticky; top:0; z-index:20; display:flex; align-items:center; gap:14px;
  padding:12px 20px; background:var(--bg); border-bottom:1px solid var(--line);
}
.brand{display:flex; flex-direction:column; line-height:1.25; color:var(--fg)}
.brand:hover{text-decoration:none}
.brand strong{font-size:15px; letter-spacing:-.01em}
.brand span{font-size:12px; color:var(--fg-mute)}
.burger{display:none; font-size:20px; cursor:pointer; padding:2px 8px; border:1px solid var(--line); border-radius:8px}

/* ---------- layout ---------- */
.shell{display:flex; align-items:flex-start; max-width:1240px; margin:0 auto}
.sidebar{
  position:sticky; top:57px; flex:0 0 var(--sidebar); width:var(--sidebar);
  max-height:calc(100vh - 57px); overflow-y:auto; padding:22px 14px 40px;
  border-right:1px solid var(--line);
}
.nav-group{
  font-size:11px; font-weight:700; letter-spacing:.09em; text-transform:uppercase;
  color:var(--fg-mute); margin:20px 0 8px 10px;
}
.nav-group:first-child{margin-top:0}
.sidebar ul{list-style:none; margin:0; padding:0}
.sidebar li a{
  display:block; padding:7px 10px; border-radius:7px; font-size:14px; color:var(--fg);
}
.sidebar li a:hover{background:var(--bg-soft); text-decoration:none}
.sidebar li a.active{background:var(--accent-soft); color:var(--accent); font-weight:600}
.content{flex:1 1 auto; min-width:0; max-width:var(--maxw); padding:34px 30px 80px}

/* ---------- typography ---------- */
.content h1,.content h2,.content h3,.content h4{
  line-height:1.3; letter-spacing:-.015em; scroll-margin-top:70px;
}
.content h1{font-size:31px; margin:0 0 22px}
.content h2{font-size:23px; margin:44px 0 14px; padding-bottom:8px; border-bottom:1px solid var(--line)}
.content h3{font-size:18px; margin:30px 0 10px}
.content h4{font-size:16px; margin:24px 0 8px}
.anchor{
  float:left; margin-left:-.75em; padding-right:.25em; color:var(--fg-mute);
  opacity:0; font-weight:400; text-decoration:none;
}
h1:hover .anchor,h2:hover .anchor,h3:hover .anchor,h4:hover .anchor{opacity:.55}
.content p{margin:14px 0}
.content ul,.content ol{padding-left:26px}
.content li{margin:5px 0}
.content img{max-width:100%; height:auto; border:1px solid var(--line); border-radius:10px; background:#fff}
.content video{max-width:100%; height:auto; display:block; border:1px solid var(--line); border-radius:10px; background:#000; margin:18px 0}
.content hr{border:0; border-top:1px solid var(--line); margin:34px 0}

/* ---------- code ---------- */
code{
  font-family:ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,monospace;
  font-size:.87em; background:var(--bg-code); padding:.15em .4em; border-radius:5px;
}
pre{
  background:var(--bg-code); border:1px solid var(--line); border-radius:10px;
  padding:14px 16px; overflow-x:auto; line-height:1.5;
}
pre code{background:none; padding:0; font-size:13px}
pre.mermaid{
  background:var(--bg-soft); text-align:center; border-style:dashed; padding:18px;
}
pre.mermaid svg{max-width:100%; height:auto}

/* ---------- tables ---------- */
.table-wrap{overflow-x:auto; margin:18px 0; -webkit-overflow-scrolling:touch}
.content table{border-collapse:collapse; width:100%; font-size:14.5px}
.content th,.content td{border:1px solid var(--line); padding:8px 11px; text-align:left; vertical-align:top}
.content th{background:var(--bg-soft); font-weight:650}
.content tbody tr:nth-child(even){background:color-mix(in srgb, var(--bg-soft) 55%, transparent)}

/* ---------- blockquote ---------- */
.content blockquote{
  margin:18px 0; padding:12px 16px; border-left:3px solid var(--accent);
  background:var(--bg-soft); border-radius:0 8px 8px 0;
}
.content blockquote p{margin:6px 0}
.content blockquote:has(> p:first-child > strong:first-child),
.content blockquote p:first-child:has(+ p){}

/* ---------- footer ---------- */
.foot{
  border-top:1px solid var(--line); padding:22px 30px; text-align:center;
  color:var(--fg-mute); font-size:13px;
}

/* ---------- responsive ---------- */
@media (max-width:900px){
  .burger{display:inline-block}
  .sidebar{
    display:none; position:fixed; top:57px; left:0; bottom:0; width:min(85vw,300px);
    background:var(--bg); z-index:19; box-shadow:0 10px 40px rgba(0,0,0,.18);
  }
  #navtoggle:checked ~ .shell .sidebar{display:block}
  .content{padding:24px 18px 70px; max-width:100%}
  .content h1{font-size:26px}
  .content h2{font-size:20px}
}
"""


# ----------------------------------------------------------------------------
# Build
# ----------------------------------------------------------------------------
def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT, exist_ok=True)

    with open(os.path.join(OUT, "style.css"), "w", encoding="utf-8") as f:
        f.write(CSS)
    # tắt xử lý Jekyll trên GitHub Pages
    open(os.path.join(OUT, ".nojekyll"), "w").close()

    md = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists", "attr_list"])

    built = 0
    for md_rel, label, _group in NAV:
        src = os.path.join(ROOT, md_rel)
        if not os.path.exists(src):
            print(f"  bỏ qua (không có): {md_rel}")
            continue

        text = open(src, encoding="utf-8").read()
        md.reset()
        body = md.convert(text)
        body = fix_mermaid(body)
        body = embed_videos(body)
        body = wrap_tables(body)
        body = add_heading_ids(body)
        body = rewrite_links(body, md_rel)

        out_rel = html_path(md_rel)
        out_abs = os.path.join(OUT, out_rel)
        os.makedirs(os.path.dirname(out_abs) or OUT, exist_ok=True)

        m = re.search(r"<h1[^>]*>(.*?)</h1>", body, re.S)
        h1 = re.sub(r"<[^>]+>", "", m.group(1)).strip() if m else label

        page = PAGE.format(
            title=f"{h1} — {SITE_TITLE}",
            site=SITE_TITLE,
            sub=SITE_SUB,
            css=rel_link(out_rel, "style.css"),
            home=rel_link(out_rel, "index.html"),
            nav=build_nav(md_rel),
            body=body,
        )
        with open(out_abs, "w", encoding="utf-8") as f:
            f.write(page)
        built += 1

    # sao chép ảnh giữ nguyên cấu trúc thư mục
    imgs = 0
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames
                       if d not in {".git", ".github", "_site", "site", "__pycache__"}]
        for fn in filenames:
            if os.path.splitext(fn)[1].lower() not in IMAGE_EXT | VIDEO_EXT:
                continue
            src = os.path.join(dirpath, fn)
            rel = os.path.relpath(src, ROOT)
            dst = os.path.join(OUT, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
            imgs += 1

    # sao chép file chương trình để có thể tải trực tiếp từ site
    progs = 0
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames
                       if d not in {".git", ".github", "_site", "site", "__pycache__"}]
        for fn in filenames:
            if os.path.splitext(fn)[1].lower() not in CODE_EXT:
                continue
            src = os.path.join(dirpath, fn)
            rel = os.path.relpath(src, ROOT)
            dst = os.path.join(OUT, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
            progs += 1

    # sao chép các file gốc được link tới (LICENSE…)
    extras = 0
    for name in EXTRA_FILES:
        src = os.path.join(ROOT, name)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(OUT, name))
            extras += 1

    print(f"✅ {built} trang HTML · {imgs} ảnh/video · {progs} file chương trình · {extras} file khác  ->  {OUT}")


if __name__ == "__main__":
    main()
