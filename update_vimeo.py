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
  try {
    Object.keys(localStorage).forEach(k => {
      if (k.toLowerCase().includes('star') || k.toLowerCase().includes('feat') || k.toLowerCase().includes('fav')) {
        localStorage.removeItem(k);
      }
    });
  } catch (e) {}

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
        raise RuntimeError
