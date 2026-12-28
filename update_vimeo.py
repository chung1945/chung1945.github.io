import json
import os
import re
import urllib.request

TOKEN = os.environ["VIMEO_TOKEN"]
USER_ID = "user14515180"
HTML_FILE = "index.html"

HIDE_UI_CSS = """<style id="auto-hide-ui">
  /* 隱藏卡片右上角星星編輯掣，改由 Vimeo Tag 統一控制 */
  button[title*="精選"],
  button[aria-label*="精選"],
  button[onclick*="toggleStar"],
  button[onclick*="toggleFeatured"],
  .star-btn {
    display: none !important;
  }
  /* 隱藏「其他精選」掣（無論佢內部 data-cat 叫咩名） */
  button[data-cat="untitled"],
  button[data-filter="untitled"],
  button[data-cat="other"],
  button[data-filter="other"],
  .auto-hidden-btn {
    display: none !important;
  }
</style>
<script id="auto-hide-script">
  // 頁面載入後自動按文字搵出並隱藏「其他精選」掣同舊嘅星星提示文字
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
  }
  document.addEventListener('DOMContentLoaded', cleanPortfolioUI);
  setTimeout(cleanPortfolioUI, 300);
  setTimeout(cleanPortfolioUI, 1000);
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

    existing_lines = {}
    for line in block_content.splitlines():
        m_id = re.search(r'\["(\d+)",', line)
        if m_id:
            existing_lines[m_id.group(1)] = line.rstrip(",")

    vimeo_list = fetch_all_vimeo_videos()

    if not vimeo_list:
        raise RuntimeError("Vimeo returned 0 videos; aborting sync to protect existing data.")

    new_block_lines = []
    added_count = 0
    for v in vimeo_list:
        vid = v["id"]
        feat_str = "true" if v["featured"] else "false"
        if vid in existing_lines:
            line = existing_lines[vid]
            line = re.sub(r',\s*(true|false),\s*(true|false)\]\s*$', rf', {feat_str}, \2]', line)
            new_block_lines.append(line)
        else:
            cat = guess_category(v["name"])
            safe_title = v["name"].replace('"', '\\"')
            row = f'      ["{vid}", "{safe_title}", "{safe_title}", "{cat}", "{v["duration"]}", "", {feat_str}, false]'
            new_block_lines.append(row)
            added_count += 1

    new_block_lines.sort(key=lambda s: int(re.search(r'\["(\d+)",', s).group(1)), reverse=True)

    new_block = "\n" + ",\n".join(new_block_lines)
    updated_html = html[:match.start()] + prefix + new_block + suffix + html[match.end():]

    # 移除舊嘅 auto-hide-ui / auto-hide-script，再插入最新版本
    updated_html = re.sub(r'<style id="auto-hide-ui">.*?</style>\s*', '', updated_html, flags=re.DOTALL)
    updated_html = re.sub(r'<script id="auto-hide-script">.*?</script>\s*', '', updated_html, flags=re.DOTALL)
    if "</head>" in updated_html:
        updated_html = updated_html.replace("</head>", f"{HIDE_UI_CSS}\n</head>", 1)

    total = len(new_block_lines)
    updated_html = re.sub(
        r"WORKS.*?(\d+)\s*條真實作品",
        f'WORKS <span class="font-serif italic font-normal text-ash" data-i18n="works_sub">全部 {total} 條真實作品',
        updated_html
    )
    updated_html = re.sub(r"(\d+)\s*Reels", f"{total} Reels", updated_html)
    updated_html = re.sub(r"瀏覽全部\s*(\d+)\s*條作品", f"瀏覽全部 {total} 條作品", updated_html)
    updated_html = re.sub(r"作品集\s*(\d+)", f"作品集 {total}", updated_html)
    updated_html = re.sub(r"Works\s*(\d+)", f"Works {total}", updated_html)
    updated_html = re.sub(r"VIMEO\s*·\s*(\d+)\s*DIRECT LINKS", f"VIMEO · {total} DIRECT LINKS", updated_html)

    if updated_html == html:
        print("Already synced. No changes needed.")
        return

    with open(HTML_FILE, "w", encoding="utf-8") as f:
        f.write(updated_html)

    feat_total = sum(1 for v in vimeo_list if v["featured"])
    print(f"Sync complete! Total: {total} (Added: {added_count}, Featured: {feat_total})")

if __name__ == "__main__":
    main()
