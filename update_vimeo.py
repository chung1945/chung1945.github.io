import json
import os
import re
import urllib.request

TOKEN = os.environ["VIMEO_TOKEN"]
USER_ID = "user14515180"
HTML_FILE = "index.html"

def build_hide_ui_and_hd_block(thumb_map, total):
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
  .auto-hidden-btn,
  .auto-hidden-play-btn,
  .auto-hidden-hint,
  .auto-hidden-badge {{
    display: none !important;
    opacity: 0 !important;
    pointer-events: none !important;
  }}

  /* 純 CSS 鎖死金句字級（原本大細 × 0.8），確保每次更新 100% 統一唔會跳大細 */
  h1 {{
    font-size: clamp(2rem, 5.12vw, 4.2rem) !important;
    line-height: 1.08 !important;
  }}
  h1 [data-i18n="hero_h1_bottom"] {{
    font-size: clamp(1.76rem, 4.32vw, 3.6rem) !important;
    font-style: normal !important;
    line-height: 1.15 !important;
  }}
  h1 span, h1 em, h1 i {{
    font-style: normal !important;
  }}

  /* WORKS 旁邊細字：繼承網頁原本字體，只轉直身 */
  [data-i18n="works_sub"],
  .clean-works-sub {{
    font-style: normal !important;
    font-weight: 400 !important;
    font-size: 0.42em !important;
    letter-spacing: 0.2em !important;
    text-transform: uppercase !important;
    color: rgba(255, 255, 255, 0.48) !important;
    margin-left: 0.9em !important;
    vertical-align: middle !important;
  }}

  /* 頂部公司名「1945 壹玖肆伍」+ IG Logo：完全垂直置中對齊，唔會高高低低 */
  .studio-mark-inline {{
    display: inline-flex;
    align-items: center;
    gap: 0.5em;
    margin-left: 1.2em;
    padding-left: 1.2em;
    border-left: 1px solid rgba(229, 184, 105, 0.35);
    color: #E5B869 !important;
    font-weight: 500;
    letter-spacing: 0.14em;
    white-space: nowrap;
    line-height: 1;
    vertical-align: middle;
  }}
  .studio-mark-inline .studio-zh {{
    color: #E5B869 !important;
    font-weight: 500;
    letter-spacing: 0.18em;
    font-size: 0.96em;
    line-height: 1;
  }}

  /* IG 官方原色 Logo 統一樣式（頂部、底部） */
  .studio-ig-link {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    text-decoration: none;
    transition: transform 0.25s ease, opacity 0.25s ease;
    line-height: 1;
    vertical-align: middle;
    flex-shrink: 0;
  }}
  .studio-ig-link:hover {{
    transform: scale(1.1);
    opacity: 0.92;
  }}
  .studio-top-ig {{
    margin-left: 0.35em;
  }}
  .studio-top-ig svg {{
    width: 17px;
    height: 17px;
    display: block;
  }}
  .studio-card-ig-icon {{
    display: inline-flex;
    align-items: center;
    vertical-align: middle;
    margin-right: 6px;
  }}
  .studio-card-ig-icon svg {{
    width: 13px;
    height: 13px;
    display: block;
  }}

  /* Footer 落款版權列：垂直置中對齊 */
  .studio-footer-mark {{
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 12px;
    flex-wrap: wrap;
    text-align: center;
    padding: 36px 16px 48px;
    font-size: 11px;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: rgba(255, 255, 255, 0.45);
    border-top: 1px solid rgba(255, 255, 255, 0.06);
    margin-top: 40px;
    line-height: 1;
  }}
  .studio-footer-mark .studio-zh {{
    letter-spacing: 0.22em;
    margin-left: 0.35em;
  }}
  .studio-footer-mark .studio-ig-link svg {{
    width: 18px;
    height: 18px;
    display: block;
  }}

  /* 影院級 Screening Room（審片室）播片彈窗設計 */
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
  const IG_URL = 'https://www.instagram.com/chungchow1945/';

  // Instagram 官方原色漸層 SVG Logo
  function makeIgSvg(gradId) {{
    return '<svg viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">'
      + '<defs>'
      + '<radialGradient id="' + gradId + '" cx="30%" cy="107%" r="150%">'
      + '<stop offset="0%" stop-color="#fdf497"/>'
      + '<stop offset="5%" stop-color="#fdf497"/>'
      + '<stop offset="45%" stop-color="#fd5949"/>'
      + '<stop offset="60%" stop-color="#d6249f"/>'
      + '<stop offset="90%" stop-color="#285AEB"/>'
      + '</radialGradient>'
      + '</defs>'
      + '<rect x="0" y="0" width="24" height="24" rx="6" ry="6" fill="url(#' + gradId + ')"/>'
      + '<rect x="4.5" y="4.5" width="15" height="15" rx="4.2" ry="4.2" fill="none" stroke="#ffffff" stroke-width="1.8"/>'
      + '<circle cx="12" cy="12" r="3.5" fill="none" stroke="#ffffff" stroke-width="1.8"/>'
      + '<circle cx="16.4" cy="7.6" r="1.1" fill="#ffffff"/>'
      + '</svg>';
  }}

  const BEAUTY_TAGLINE = ["還原通透膚質", "細膩膚色過渡，成就美妝級原生光感"];
  const OTHER_TAGLINES = [
    ["塑造畫面情緒", "光影之間，定義商業質感"],
    ["為影像注入溫度", "暗部藏著細節，高光留住靈魂"],
    ["重塑光影與肌理", "讓每個品牌，擁有專屬的銀幕語氣"],
    ["極致還原與風格化", "在精準色準與電影感之間取得平衡"],
    ["以色彩引導視線", "毫秒之間，定調商業片的視覺張力"]
  ];

  const stageTaglineCache = {{}};

  function pickTaglineForTitle(title) {{
    const t = (title || '').toLowerCase();
    if (/(shiseido|ahc|sunplay|hadalabo|nu skin|relfydess|collagen|lancome|lancôme|clarins|estee|kiehl|mac |biore|olay|belotero|glycel|dermes|reenex|ponds|lip|eye|serum|cream|uv|skin|beauty|makeup)/.test(t)) {{
      return BEAUTY_TAGLINE;
    }}
    const key = t || '__default__';
    if (!stageTaglineCache[key]) {{
      stageTaglineCache[key] = OTHER_TAGLINES[Math.floor(Math.random() * OTHER_TAGLINES.length)];
    }}
    return stageTaglineCache[key];
  }}

  function syncHeroTaglineToStage() {{
    const h1 = document.querySelector('h1');
    const stage = document.getElementById('hero-stage');
    if (!h1 || !stage) return;
    const topEl = h1.querySelector('[data-i18n="hero_h1_top"]');
    const botEl = h1.querySelector('[data-i18n="hero_h1_bottom"]');
    if (!topEl || !botEl) return;

    const stageTitleEl = stage.querySelector('h2');
    const title = stageTitleEl ? stageTitleEl.textContent.trim() : '';
    const pair = pickTaglineForTitle(title);

    if (topEl.textContent !== pair[0]) topEl.textContent = pair[0];
    if (botEl.textContent !== pair[1]) botEl.textContent = pair[1];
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

  function injectDirectContactIgRow() {{
    if (document.querySelector('[data-studio-ig-row="1"]')) return;

    // 精準搵到「直接聯絡 / DIRECT CONTACT」入面嘅 WhatsApp 連結框
    const waLinks = Array.from(document.querySelectorAll('a[href*="wa.me"], a[href*="whatsapp"], a[href*="93596070"]'));
    let targetWa = null;
    for (const a of waLinks) {{
      if (a.textContent && a.textContent.toUpperCase().includes('WHATSAPP')) {{
        targetWa = a;
      }}
    }}
    if (!targetWa && waLinks.length > 0) {{
      targetWa = waLinks[waLinks.length - 1];
    }}
    if (!targetWa || !targetWa.parentElement) return;

    // 直接複製 WhatsApp 嗰一欄嘅結構與原裝 CSS Class，100% 一致
    const igRow = targetWa.cloneNode(true);
    igRow.setAttribute('href', IG_URL);
    igRow.setAttribute('target', '_blank');
    igRow.setAttribute('rel', 'noopener noreferrer');
    igRow.setAttribute('data-studio-ig-row', '1');

    // 替換細標籤為 IG 原色 Logo + INSTAGRAM，替換數字為 @chungchow1945
    let labelUpdated = false;
    let valueUpdated = false;
    igRow.querySelectorAll('span, div, p').forEach(el => {{
      if (el.children.length === 0) {{
        const txt = (el.textContent || '').trim();
        if (!labelUpdated && txt.toUpperCase().includes('WHATSAPP')) {{
          el.innerHTML = '<span class="studio-card-ig-icon">' + makeIgSvg('ig-grad-card') + '</span>INSTAGRAM';
          el.style.display = 'inline-flex';
          el.style.alignItems = 'center';
          labelUpdated = true;
        }} else if (!valueUpdated && (txt.includes('93596070') || txt.includes('+852'))) {{
          el.textContent = '@chungchow1945';
          valueUpdated = true;
        }}
      }}
    }});

    targetWa.parentElement.appendChild(igRow);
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

    // 位置 1：最頂個名附近（1945 壹玖肆伍 隔離，完全垂直置中）
    if (!document.querySelector('.studio-mark-inline')) {{
      document.querySelectorAll('p, span, div').forEach(el => {{
        if (el.children.length === 0) {{
          const txt = (el.textContent || '').toUpperCase();
          if (txt.includes('FREELANCE SENIOR COMMERCIAL COLORIST') && txt.includes('20+ YEARS')) {{
            el.style.display = 'inline-flex';
            el.style.alignItems = 'center';
            el.style.flexWrap = 'wrap';
            el.style.rowGap = '6px';
            const mark = document.createElement('span');
            mark.className = 'studio-mark-inline';
            mark.style.color = goldColor;
            mark.innerHTML = '<span>1945</span><span class="studio-zh">壹玖肆伍</span>'
              + '<a class="studio-ig-link studio-top-ig" href="' + IG_URL + '" target="_blank" rel="noopener noreferrer" aria-label="Instagram">'
              + makeIgSvg('ig-grad-top') + '</a>';
            el.appendChild(mark);
          }}
        }}
      }});
    }}

    // 位置 2：「直接聯絡 / DIRECT CONTACT」入面加第 3 欄 IG
    injectDirectContactIgRow();

    // 位置 3：最底版權列（Footer）
    if (!document.querySelector('.studio-footer-mark') && document.body) {{
      const foot = document.createElement('div');
      foot.className = 'studio-footer-mark';
      foot.innerHTML = '<span>&copy; 2026 CHUNG CHOW &nbsp;&middot;&nbsp; 1945<span class="studio-zh">壹玖肆伍</span></span>'
        + '<span>&middot;</span>'
        + '<a class="studio-ig-link" href="' + IG_URL + '" target="_blank" rel="noopener noreferrer" aria-label="Instagram">'
        + makeIgSvg('ig-grad-footer') + '</a>';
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
    syncHeroTaglineToStage();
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
      syncHeroTaglineToStage();
      hideAllPlayOverlays();
      hideVimeoBranding();
      upgradeSectionLabelsAndHints();
      hideCardBadges();
    }}, 80);
    setTimeout(() => {{
      syncHeroTaglineToStage();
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

    # 絕不改動你現有嘅 Google Fonts <link>，只替換注入區塊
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
