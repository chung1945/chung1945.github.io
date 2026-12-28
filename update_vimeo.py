import json
import os
import re
import urllib.request

TOKEN = os.environ["VIMEO_TOKEN"]
USER_ID = "user14515180"
HTML_FILE = "index.html"

HIDE_UI_CSS = """<style id="auto-hide-ui">
  button[title*="精選"],
  button[aria-label*="精選"],
  button[onclick*="toggleStar"],
  button[onclick*="toggleFeatured"],
  .star-btn,
  button[data-cat="untitled"],
  button[data-filter="untitled"],
  button[data-cat="other"],
  button[data-filter="other"],
  .auto-hidden-btn {
    display: none !important;
  }
</style>
<script id="auto-hide-script">
  try { localStorage.clear(); } catch (e) {}

  function cleanPortfolioUI() {
    document.querySelectorAll('button').forEach(btn => {
      if (btn.textContent.includes('其他精選')) {
        btn.style.display = 'none';
      }
    });
    document.querySelectorAll('p, span, div').forEach(el => {
      if (el.children.length === 0 && el.textContent.includes('按卡片右上角') && el.textContent.includes('精選大舞台')) {
        el.style.display = 'none';
      }
    });
    document.querySelectorAll('p, span, div').forEach(el => {
      if (el.children.length === 0 && el.textContent.toUpperCase().includes('SENIOR COMMERCIAL COLORIST') && el.textContent.toUpperCase().includes('HONG KONG')) {
        el.textContent = 'FREELANCE SENIOR COMMERCIAL COLORIST · WORLDWIDE / REMOTE · 20+ YEARS';
      }
    });
    document.querySelectorAll('h1 span, h2 span').forEach(sp => {
      if (sp.textContent.trim() === '.' || sp.textContent.trim() === '·') {
        sp.style.display = 'none';
      }
    });
  }
  document.addEventListener('DOMContentLoaded', cleanPortfolioUI);
  setTimeout(cleanPortfolioUI, 200);
  setTimeout(cleanPortfolioUI, 800);
</script>"""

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
            videos.append({
                "id": vid,
                "name": name,
                "duration": dur_str,
                "featured": is_featured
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

    new_rows = []
    added_count = 0
    for v in vimeo_list:
        vid = v["id"]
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
        updated_html = updated_html.replace("</head>", f"{HIDE_UI_CSS}\n</head>", 1)

    total = len(new_rows)
    feat_total = sum(1 for r in new_rows if r[6])

    # 全面更新 WhatsApp / 社交平台預覽標題與作品數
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
    # 兜底：如果原本無 og:title，自動補返上去
    if 'property="og:title"' not in updated_html.lower() and "</head>" in updated_html:
        updated_html = updated_html.replace("</head>", f'<meta property="og:title" content="{new_share_title}">\n</head>', 1)

    # 全面替換所有「97 Works」或舊嘅數字字眼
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
        print(f"Already synced. Total: {total}, Featured: {feat_total}")
        return

    with open(HTML_FILE, "w", encoding="utf-8") as f:
        f.write(updated_html)

    print(f"Sync complete! Total: {total}, Added: {added_count}, Featured: {feat_total}")

if __name__ == "__main__":
    main()
