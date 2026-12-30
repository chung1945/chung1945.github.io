import json
import os
import re
import urllib.request

TOKEN = os.environ["VIMEO_TOKEN"]
USER_ID = "user14515180"
HTML_FILE = "index.html"

def build_hide_ui_and_hd_block(thumb_map):
    thumb_json = json.dumps(thumb_map, ensure_ascii=False)
    return f"""<style id="auto-hide-ui">
  button[title*="精選"],
  button[aria-label*="精選"],
  button[onclick*="toggleStar"],
  button[onclick*="toggleFeatured"],
  .star-btn,
  button[data-cat="untitled"],
  button[data-filter="untitled"],
  button[data-cat="other"],
  button[data-filter="other"],
  .auto-hidden-btn {{
    display: none !important;
  }}

  /* 放大播片彈窗 (Modal / Lightbox) 到大螢幕劇院尺寸 */
  .enlarged-video-modal {{
    width: 92vw !important;
    max-width: 1280px !important;
  }}
  .enlarged-video-frame-wrap {{
    width: 100% !important;
    aspect-ratio: 16 / 9 !important;
    max-height: 82vh !important;
  }}
  .enlarged-video-frame-wrap iframe,
  iframe[src*="player.vimeo.com"] {{
    width: 100% !important;
    height: 100% !important;
  }}
</style>
<script id="auto-hide-script">
  try {{ localStorage.clear(); }} catch (e) {{}}

  const VIMEO_HD_THUMBS = {thumb_json};

  function upgradeMediaToHD() {{
    // 1. 強制將所有卡片縮圖換成 Vimeo 最高清版本
    document.querySelectorAll('img').forEach(img => {{
      const src = img.getAttribute('src') || '';
      let matchedId = null;
      const card = img.closest('a, article, [data-id], div');
      if (card) {{
        const href = card.getAttribute('href') || (card.querySelector('a[href*="vimeo.com"]') ? card.querySelector('a[href*="vimeo.com"]').getAttribute('href') : '');
        const mHref = href && href.match(/vimeo\\.com\\/(?:video\\/)?(\\d+)/);
        if (mHref && VIMEO_HD_THUMBS[mHref[1]]) {{
          matchedId = mHref[1];
        }}
        if (!matchedId && card.textContent) {{
          const mTxt = card.textContent.match(/ID\\s*(\\d{{6,}})/i);
          if (mTxt && VIMEO_HD_THUMBS[mTxt[1]]) {{
            matchedId = mTxt[1];
          }}
        }}
      }}
      if (matchedId && VIMEO_HD_THUMBS[matchedId] && img.src !== VIMEO_HD_THUMBS[matchedId]) {{
        img.src = VIMEO_HD_THUMBS[matchedId];
        img.removeAttribute('srcset');
      }}
    }});

    // 2. 強制所有 Vimeo 嵌入播放器優先 4K/最高畫質播放，並放大所屬彈窗
    document.querySelectorAll('iframe[src*="player.vimeo.com"]').forEach(iframe => {{
      let src = iframe.getAttribute('src') || '';
      if (!src.includes('quality=')) {{
        const sep = src.includes('?') ? '&' : '?';
        iframe.setAttribute('src', src + sep + 'quality=4k&dnt=1');
      }} else if (src.includes('quality=1080p')) {{
        iframe.setAttribute('src', src.replace('quality=1080p', 'quality=4k'));
      }}
      const wrap = iframe.parentElement;
      if (wrap) {{
        wrap.classList.add('enlarged-video-frame-wrap');
        const modal = wrap.parentElement;
        if (modal && modal.tagName !== 'BODY') {{
          modal.classList.add('enlarged-video-modal');
          const outer = modal.parentElement;
          if (outer && outer.tagName !== 'BODY' && getComputedStyle(outer).position === 'fixed') {{
            modal.style.width = '92vw';
            modal.style.maxWidth = '1280px';
          }}
        }}
      }}
    }});
  }}

  function cleanPortfolioUI() {{
    document.querySelectorAll('button').forEach(btn => {{
      if (btn.textContent.includes('其他精選')) {{
        btn.style.display = 'none';
      }}
    }});
    document.querySelectorAll('p, span, div').forEach(el => {{
      if (el.children.length === 0 && el.textContent.includes('按卡片右上角') && el.textContent.includes('精選大舞台')) {{
        el.style.display = 'none';
      }}
    }});
    document.querySelectorAll('p, span, div').forEach(el => {{
      if (el.children.length === 0 && el.textContent.toUpperCase().includes('SENIOR COMMERCIAL COLORIST') && el.textContent.toUpperCase().includes('HONG KONG')) {{
        el.textContent = 'FREELANCE SENIOR COMMERCIAL COLORIST · WORLDWIDE / REMOTE · 20+ YEARS';
      }}
    }});
    document.querySelectorAll('h1 span, h2 span').forEach(sp => {{
      if (sp.textContent.trim() === '.' || sp.textContent.trim() === '·') {{
        sp.style.display = 'none';
      }}
    }});
    upgradeMediaToHD();
  }}

  document.addEventListener('DOMContentLoaded', cleanPortfolioUI);
  setTimeout(cleanPortfolioUI, 200);
  setTimeout(cleanPortfolioUI, 800);
  setTimeout(cleanPortfolioUI, 1800);

  const hdObserver = new MutationObserver(() => {{
    upgradeMediaToHD();
  }});
  document.addEventListener('DOMContentLoaded', () => {{
    hdObserver.observe(document.body, {{ childList: true, subtree: true }});
  }});
</script>"""

def get_best_thumbnail(item):
    sizes = item.get("pictures", {}).get("sizes", [])
    if not sizes:
        return ""
    best = max(sizes, key=lambda s: s.get("width", 0))
    return best.get("link", "")

def fetch_all_vimeo_videos():
    videos = []
    url = f"https://api.vimeo.com/users/{USER_ID}/videos?per_page=100&sort=date&direction=desc"
    while url:
        req = urllib.request.Request(url, headers={
            "Authorization": f"bearer {TOKEN}",
            "Accept": "application/vnd.vimeo.*+json;version=3.4"
        })
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        for item in data.get("data", []):
            vid = item["uri"].split("/")[-1]
            name = item.get("name", "").strip()
            dur_sec = item.get("duration", 0)
            dur_str = f"{dur_sec//60:02d}:{dur_sec%60:02d}" if dur_sec else ""
            tags = [t.get("name", "").strip().lower() for t in item.get("tags", [])]
            is_featured = any(t in ("featured", "精選") for t in tags)
            hd_thumb = get_best_thumbnail(item)
            videos.append({
                "id": vid,
                "name": name,
                "duration": dur_str,
                "featured": is_featured,
                "thumb": hd_thumb
            })
        next_page = data.get("paging", {}).get("next")
        url = f"https://api.vimeo.com{next_page}" if next_page else None
    return videos

def guess_category(title):
    t = title.lower()
    if any(k in t for k in ["mv", "song", "official"]):
        return "mv"
    if any(k in t for k in ["shiseido", "ahc", "holdbody", "sunplay", "hadalabo", "nu skin", "relfydess", "collagen", "herbalgy", "globalab", "lacelle", "mentholatum"]):
        return "beauty"
    if any(k in t for k in ["sales", "pavilia", "cr land", "grand austin", "house muse", "scmp", "kings road"]):
        return "property"
    if any(k in t for k in ["asahi", "dreyer", "simmons", "casablanca", "cadbury", "ebm", "vinda", "foursea"]):
        return "lifestyle"
    return "tech"

def main():
    with open(HTML_FILE, "r", encoding="utf-8") as f:
        html = f.read()

    pattern = re.compile(r"(const RAW_VIDEOS = \[)(.*?)(\n\s*\];)", re.DOTALL)
    match = pattern.search(html)
    if not match:
        raise RuntimeError("RAW_VIDEOS block not found in index.html")

    prefix, block_content, suffix = match.group(1), match.group(2), match.group(3)

    existing_rows = {}
    for line in block_content.splitlines():
        s = line.strip().rstrip(",")
        if s.startswith("[") and s.endswith("]"):
            try:
                row = json.loads(s)
                if len(row) >= 7:
                    existing_rows[str(row[0])] = row
            except Exception:
                pass

    vimeo_list = fetch_all_vimeo_videos()
    if not vimeo_list:
        raise RuntimeError("Vimeo returned 0 videos; aborting sync to protect existing data.")

    thumb_map = {}
    new_rows = []
    added_count = 0
    for v in vimeo_list:
        vid = v["id"]
        if v["thumb"]:
            thumb_map[vid] = v["thumb"]
        if vid in existing_rows:
            row = existing_rows[vid]
            row[6] = bool(v["featured"])
            new_rows.append(row)
        else:
            cat = guess_category(v["name"])
            new_rows.append([vid, v["name"], v["name"], cat, v["duration"], "", bool(v["featured"]), False])
            added_count += 1

    new_rows.sort(key=lambda r: int(r[0]), reverse=True)

    new_block = "\n" + ",\n".join("      " + json.dumps(r, ensure_ascii=False) for r in new_rows)
    updated_html = html[:match.start()] + prefix + new_block + suffix + html[match.end():]

    updated_html = re.sub(r'<style id="auto-hide-ui">.*?</style>\s*', '', updated_html, flags=re.DOTALL)
    updated_html = re.sub(r'<script id="auto-hide-script">.*?</script>\s*', '', updated_html, flags=re.DOTALL)
    if "</head>" in updated_html:
        updated_html = updated_html.replace("</head>", f"{build_hide_ui_and_hd_block(thumb_map)}\n</head>", 1)

    total = len(new_rows)
    feat_total = sum(1 for r in new_rows if r[6])

    # 將所有 Vimeo 播放器連結改為優先 4K 播放
    updated_html = re.sub(r'quality=1080p', 'quality=4k', updated_html)
    updated_html = re.sub(
        r'(player\.vimeo\.com/video/[\d\$\{\}a-zA-Z_.]+)(\?[^"\'`\s]*)?',
        lambda m: (
            m.group(0)
            if (m.group(2) and "quality=" in m.group(2))
            else f"{m.group(1)}{m.group(2) + '&' if m.group(2) else '?'}quality=4k"
        ),
        updated_html
    )

    new_share_title = f"CHUNG CHOW — Freelance Senior Commercial Colorist · Worldwide / Remote · {total} Works"
    updated_html = re.sub(
        r"<title>.*?</title>",
        f"<title>{new_share_title}</title>",
        updated_html,
        flags=re.DOTALL | re.IGNORECASE
    )
    updated_html = re.sub(
        r'<meta[^>]*property=["\']og:title["\'][^>]*>',
        f'<meta property="og:title" content="{new_share_title}">',
        updated_html,
        flags=re.IGNORECASE
    )
    updated_html = re.sub(
        r'<meta[^>]*name=["\']twitter:title["\'][^>]*>',
        f'<meta name="twitter:title" content="{new_share_title}">',
        updated_html,
        flags=re.IGNORECASE
    )
    if 'property="og:title"' not in updated_html.lower() and "</head>" in updated_html:
        updated_html = updated_html.replace("</head>", f'<meta property="og:title" content="{new_share_title}">\n</head>', 1)

    updated_html = re.sub(
        r"WORKS.*?(\d+)\s*條真實作品",
        f'WORKS <span class="font-serif italic font-normal text-ash" data-i18n="works_sub">全部 {total} 條真實作品',
        updated_html
    )
    updated_html = re.sub(r"(\d+)\s*Reels", f"{total} Reels", updated_html)
    updated_html = re.sub(r"(\d+)\s*Works", f"{total} Works", updated_html, flags=re.IGNORECASE)
    updated_html = re.sub(r"瀏覽全部\s*(\d+)\s*條作品", f"瀏覽全部 {total} 條作品", updated_html)
    updated_html = re.sub(r"作品集\s*(\d+)", f"作品集 {total}", updated_html)
    updated_html = re.sub(r"VIMEO\s*·\s*(\d+)\s*DIRECT LINKS", f"VIMEO · {total} DIRECT LINKS", updated_html)
    updated_html = re.sub(
        r"Senior Commercial Colorist\s*(?:·|&middot;)\s*Hong Kong\s*(?:·|&middot;)\s*20\+\s*Years",
        "FREELANCE SENIOR COMMERCIAL COLORIST · WORLDWIDE / REMOTE · 20+ YEARS",
        updated_html,
        flags=re.IGNORECASE
    )

    if updated_html == html:
        print(f"Already synced. Total: {total}, Featured: {feat_total}, HD Thumbs: {len(thumb_map)}")
        return

    with open(HTML_FILE, "w", encoding="utf-8") as f:
        f.write(updated_html)

    print(f"Sync complete! Total: {total}, Added: {added_count}, Featured: {feat_total}, HD Thumbs: {len(thumb_map)}")

if __name__ == "__main__":
    main()
