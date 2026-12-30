import json
import os
import re
import urllib.request

TOKEN = os.environ["VIMEO_TOKEN"]
USER_ID = "user14515180"
HTML_FILE = "index.html"

def build_hide_ui_and_hd_block(thumb_map, total):
    thumb_json = json.dumps(thumb_map, ensure_ascii=False)
    return f"""<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;700&family=Noto+Serif+TC:wght@300;400;500;600&display=swap" rel="stylesheet">
<style id="auto-hide-ui">
  button[title*="精選"],
  button[aria-label*="精選"],
  button[onclick*="toggleStar"],
  button[onclick*="toggleFeatured"],
  .star-btn,
  button[data-cat="untitled"],
  button[data-filter="untitled"],
  button[data-cat="other"],
  button[data-filter="other"],
  .auto-hidden-btn,
  .auto-hidden-play-btn,
  .auto-hidden-hint,
  .auto-hidden-badge {{
    display: none !important;
    opacity: 0 !important;
    pointer-events: none !important;
  }}

  /* =========================================================
     Hero 主標題專業比例修正：細緻、收緊字距、第二行絕不亂斷行
     ========================================================= */
  h1 {{
    font-family: "Noto Sans TC", -apple-system, BlinkMacSystemFont, sans-serif !important;
    font-style: normal !important;
    font-weight: 500 !important;
    line-height: 1.3 !important;
    letter-spacing: 0.02em !important;
    font-size: clamp(2rem, 3.6vw, 3.2rem) !important;
  }}
  h1 .hero-headline-main {{
    display: block !important;
    font-family: "Noto Sans TC", -apple-system, BlinkMacSystemFont, sans-serif !important;
    font-style: normal !important;
    font-weight: 500 !important;
    font-size: clamp(2rem, 3.6vw, 3.2rem) !important;
    letter-spacing: 0.02em !important;
    color: #ffffff !important;
    line-height: 1.25 !important;
  }}
  h1 .hero-headline-sub {{
    display: block !important;
    font-family: "Noto Serif TC", "Songti TC", Georgia, serif !important;
    font-style: normal !important;
    font-weight: 400 !important;
    font-size: clamp(1.15rem, 1.8vw, 1.6rem) !important;
    letter-spacing: 0.04em !important;
    color: rgba(255, 255, 255, 0.72) !important;
    line-height: 1.45 !important;
    margin-top: 0.45em !important;
  }}
  @media (min-width: 768px) {{
    h1 .hero-headline-sub {{
      white-space: nowrap !important;
    }}
  }}

  /* 移除原本肉酸嘅斜體襯線字，改為俐落直身電影感標籤 */
  [data-i18n="works_sub"],
  .clean-works-sub {{
    font-family: "Noto Sans TC", sans-serif !important;
    font-style: normal !important;
    font-weight: 400 !important;
    font-size: 0.42em !important;
    letter-spacing: 0.22em !important;
    text-transform: uppercase !important;
    color: rgba(255, 255, 255, 0.48) !important;
    margin-left: 0.9em !important;
    vertical-align: middle !important;
  }}

  /* 頂部公司名「1945 壹玖肆伍」樣式：與 CHUNG CHOW 呼應嘅金黃色 */
  .studio-mark-inline {{
    display: inline-flex;
    align-items: baseline;
    gap: 0.4em;
    margin-left: 1.2em;
    padding-left: 1.2em;
    border-left: 1px solid rgba(229, 184, 105, 0.35);
    color: #E5B869 !important;
    font-family: "Noto Sans TC", sans-serif !important;
    font-style: normal !important;
    font-weight: 500;
    letter-spacing: 0.14em;
    white-space: nowrap;
  }}
  .studio-mark-inline .studio-zh {{
    color: #E5B869 !important;
    font-style: normal !important;
    font-weight: 500;
    letter-spacing: 0.18em;
    font-size: 0.96em;
  }}

  /* Footer 落款版權列：統一低調灰白色（唔用黃色） */
  .studio-footer-mark {{
    text-align: center;
    padding: 36px 16px 48px;
    font-family: "Noto Sans TC", sans-serif !important;
    font-style: normal !important;
    font-size: 11px;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: rgba(255, 255, 255, 0.45);
    border-top: 1px solid rgba(255, 255, 255, 0.06);
    margin-top: 40px;
  }}
  .studio-footer-mark .studio-zh {{
    letter-spacing: 0.22em;
    margin-left: 0.35em;
  }}

  /* =========================================================
     影院級 Screening Room（審片室）播片彈窗設計
     ========================================================= */
  div.fixed:has(iframe[src*="player.vimeo.com"]) {{
    background: rgba(0, 0, 0, 0.96) !important;
    backdrop-filter: blur(10px) !important;
    -webkit-backdrop-filter: blur(10px) !important;
  }}

  div:has(> div > iframe[src*="player.vimeo.com"]),
  div:has(> div > div > iframe[src*="player.vimeo.com"]) {{
    width: 96vw !important;
    max-width: 1920px !important;
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    border-radius: 0 !important;
    padding: 0 !important;
    margin-left: auto !important;
    margin-right: auto !important;
  }}

  div:has(> iframe[src*="player.vimeo.com"]) {{
    width: 100% !important;
    max-width: 100% !important;
    max-height: 88vh !important;
    aspect-ratio: 16 / 9 !important;
    border-radius: 2px !important;
    overflow: hidden !important;
    background: #000000 !important;
    box-shadow: 0 25px 80px rgba(0, 0, 0, 0.9) !important;
    margin-left: auto !important;
    margin-right: auto !important;
  }}

  iframe[src*="player.vimeo.com"] {{
    width: 100% !important;
    height: 100% !important;
    border: 0 !important;
    background: #000000 !important;
  }}
</style>
<script id="auto-hide-script">
  try {{ localStorage.clear(); }} catch (e) {{}}

  const VIMEO_HD_THUMBS = {thumb_json};
  const TOTAL_WORKS = {total};

  // 最終保留 6 組標語（第 2 組為主打女性 Skincare 通透膚色質感）
  const HERO_TAGLINES = [
    ["塑造畫面情緒", "光影之間，定義商業質感"],
    ["還原通透膚質", "細膩膚色過渡，成就美妝級原生光感"],
    ["為影像注入溫度", "暗部藏著細節，高光留住靈魂"],
    ["重塑光影與肌理", "讓每個品牌，擁有專屬的銀幕語氣"],
    ["極致還原與風格化", "在精準色準與電影感之間取得平衡"],
    ["以色彩引導視線", "毫秒之間，定調商業片的視覺張力"]
  ];

  function rotateHeroTagline() {{
    const h1 = document.querySelector('h1');
    if (!h1 || h1.dataset.taglineRotated === '1') return;
    const pair = HERO_TAGLINES[Math.floor(Math.random() * HERO_TAGLINES.length)];
    h1.innerHTML =
      '<span class="hero-headline-main">' + pair[0] + '</span>' +
      '<span class="hero-headline-sub">' + pair[1] + '</span>';
    h1.dataset.taglineRotated = '1';
  }}

  function upgradeThumbsToHD() {{
    document.querySelectorAll('img').forEach(img => {{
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
  }}

  function injectStudioBranding() {{
    let goldColor = '#E5B869';
    document.querySelectorAll('span, p, div, a').forEach(el => {{
      if (el.children.length === 0 && (el.textContent || '').trim().toUpperCase() === 'CHUNG CHOW') {{
        const c = getComputedStyle(el).color;
        if (c && c !== 'rgb(255, 255, 255)') {{
          goldColor = c;
        }}
      }}
    }});

    if (!document.querySelector('.studio-mark-inline')) {{
      document.querySelectorAll('p, span, div').forEach(el => {{
        if (el.children.length === 0) {{
          const txt = (el.textContent || '').toUpperCase();
          if (txt.includes('FREELANCE SENIOR COMMERCIAL COLORIST') && txt.includes('20+ YEARS')) {{
            const mark = document.createElement('span');
            mark.className = 'studio-mark-inline';
            mark.style.color = goldColor;
            mark.innerHTML = '<span>1945</span><span class="studio-zh">壹玖肆伍</span>';
            el.appendChild(mark);
          }}
        }}
      }});
    }}

    if (!document.querySelector('.studio-footer-mark') && document.body) {{
      const foot = document.createElement('div');
      foot.className = 'studio-footer-mark';
      foot.innerHTML = '&copy; 2026 CHUNG CHOW &nbsp;&middot;&nbsp; 1945<span class="studio-zh">壹玖肆伍</span>';
      document.body.appendChild(foot);
    }}
  }}

  function hideCardBadges() {{
    document.querySelectorAll('span, div, p').forEach(el => {{
      if (el.children.length === 0) {{
        const txt = (el.textContent || '').trim();
        if (
          /^(?:SLATE\\s*)?#\\d{{2,4}}$/i.test(txt) ||
          /^\\d{{1,2}}:\\d{{2}}$/.test(txt) ||
          /^ID\\s*\\d{{5,}}$/i.test(txt)
        ) {{
          el.classList.add('auto-hidden-badge');
        }}
      }}
    }});
  }}

  function hideAllPlayOverlays() {{
    document.querySelectorAll('button, div, span').forEach(el => {{
      const cls = (el.className || '').toString();
      const hasSvg = !!el.querySelector('svg');
      const isShort = el.textContent.trim().length === 0;
      if (hasSvg && isShort) {{
        const style = getComputedStyle(el);
        const isRound = cls.includes('rounded-full') || style.borderRadius.includes('50%') || style.borderRadius.includes('9999');
        const rect = el.getBoundingClientRect();
        if (isRound && rect.width >= 32 && rect.width <= 160 && rect.height >= 32 && rect.height <= 160) {{
          el.classList.add('auto-hidden-play-btn');
        }}
      }}
    }});

    document.querySelectorAll('svg polygon, svg path').forEach(shape => {{
      const svg = shape.closest('svg');
      const wrap = svg && svg.parentElement;
      if (!wrap || wrap.tagName === 'BODY') return;
      const cls = (wrap.className || '').toString();
      if (wrap.textContent.trim().length === 0 && (cls.includes('rounded-full') || (wrap.parentElement && (wrap.parentElement.className || '').toString().includes('inset-0')))) {{
        wrap.classList.add('auto-hidden-play-btn');
      }}
    }});
  }}

  function hideVimeoBranding() {{
    document.querySelectorAll('a, button').forEach(el => {{
      const txt = (el.textContent || '').trim();
      if (txt.includes('在 Vimeo 觀看') || txt.includes('在 Vimeo 開啟原片') || txt.toLowerCase().includes('watch on vimeo')) {{
        el.classList.add('auto-hidden-btn');
      }}
    }});

    document.querySelectorAll('p, span, div').forEach(el => {{
      if (el.children.length === 0) {{
        const txt = el.textContent || '';
        if (/VIMEO\\s*\\d+/i.test(txt)) {{
          el.textContent = txt.replace(/\\s*[·•\\-]?\\s*VIMEO\\s*\\d+/gi, '').trim();
        }}
      }}
    }});
  }}

  function upgradeSectionLabelsAndHints() {{
    document.querySelectorAll('button, a').forEach(btn => {{
      const txt = (btn.textContent || '').trim();
      if (txt.includes('隨機換一組') || txt.includes('換一組')) {{
        btn.classList.add('auto-hidden-btn');
      }}
    }});

    document.querySelectorAll('[data-i18n="works_sub"], p, span, div').forEach(el => {{
      if (el.children.length === 0) {{
        const txt = el.textContent || '';
        if (txt.includes('大舞台精選') || (txt.includes('隨機抽取') && txt.includes('自訂'))) {{
          el.textContent = 'SELECTED REELS';
          el.style.letterSpacing = '0.2em';
          el.style.fontSize = '11px';
          el.style.textTransform = 'uppercase';
          el.style.opacity = '0.65';
        }}
        if (txt.includes('提示：') && (txt.includes('Vimeo') || txt.includes('嵌入') || txt.includes('Esc'))) {{
          el.classList.add('auto-hidden-hint');
        }}
        if (txt.includes('按卡片右上角') && txt.includes('精選大舞台')) {{
          el.classList.add('auto-hidden-hint');
        }}
        if (/全部\\s*\\d+\\s*條真實作品/.test(txt) || txt.trim() === 'Archive') {{
          el.textContent = '— ' + TOTAL_WORKS + ' PROJECTS';
          el.classList.remove('font-serif', 'italic');
          el.classList.add('clean-works-sub');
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
      if (el.children.length === 0 && el.textContent.toUpperCase().includes('SENIOR COMMERCIAL COLORIST') && el.textContent.toUpperCase().includes('HONG KONG')) {{
        el.textContent = 'FREELANCE SENIOR COMMERCIAL COLORIST · WORLDWIDE / REMOTE · 20+ YEARS';
      }}
    }});
    document.querySelectorAll('h1 span, h2 span').forEach(sp => {{
      if (sp.textContent.trim() === '.' || sp.textContent.trim() === '·') {{
        sp.style.display = 'none';
      }}
    }});
    rotateHeroTagline();
    upgradeSectionLabelsAndHints();
    hideVimeoBranding();
    hideAllPlayOverlays();
    hideCardBadges();
    upgradeThumbsToHD();
    injectStudioBranding();
  }}

  document.addEventListener('DOMContentLoaded', cleanPortfolioUI);
  setTimeout(cleanPortfolioUI, 300);
  setTimeout(cleanPortfolioUI, 1000);
  document.addEventListener('click', () => {{
    setTimeout(() => {{
      hideAllPlayOverlays();
      hideVimeoBranding();
      upgradeSectionLabelsAndHints();
      hideCardBadges();
    }}, 80);
    setTimeout(() => {{
      hideAllPlayOverlays();
      hideVimeoBranding();
      upgradeSectionLabelsAndHints();
      hideCardBadges();
    }}, 300);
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

    total = len(new_rows)
    feat_total = sum(1 for r in new_rows if r[6])

    updated_html = re.sub(r'<link[^>]*fonts\.googleapis\.com[^>]*>\s*', '', updated_html)
    updated_html = re.sub(r'<link[^>]*fonts\.gstatic\.com[^>]*>\s*', '', updated_html)
    updated_html = re.sub(r'<style id="auto-hide-ui">.*?</style>\s*', '', updated_html, flags=re.DOTALL)
    updated_html = re.sub(r'<script id="auto-hide-script">.*?</script>\s*', '', updated_html, flags=re.DOTALL)
    if "</head>" in updated_html:
        updated_html = updated_html.replace("</head>", f"{build_hide_ui_and_hd_block(thumb_map, total)}\n</head>", 1)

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
        f'WORKS <span class="clean-works-sub" data-i18n="works_sub">— {total} PROJECTS',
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
