import json
import os
import re
import urllib.request

TOKEN = os.environ["VIMEO_TOKEN"]
USER_ID = "user14515180"
HTML_FILE = "index.html"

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
            videos.append({
                "id": vid,
                "name": name,
                "duration": dur_str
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

    existing_ids = set(re.findall(r'\["(\d+)",', html))
    vimeo_list = fetch_all_vimeo_videos()
    new_rows = []

    for v in vimeo_list:
        if v["id"] not in existing_ids:
            cat = guess_category(v["name"])
            safe_title = v["name"].replace('"', '\\"')
            row = f'      ["{v["id"]}", "{safe_title}", "{safe_title}", "{cat}", "{v["duration"]}", "", false, false],'
            new_rows.append(row)

    if not new_rows:
        print("No new Vimeo videos found.")
        return

    marker = "const RAW_VIDEOS = ["
    idx = html.find(marker)
    if idx == -1:
        raise RuntimeError("RAW_VIDEOS not found in index.html")

    insert_pos = idx + len(marker)
    updated_html = html[:insert_pos] + "\n" + "\n".join(new_rows) + html[insert_pos:]

    total = len(existing_ids) + len(new_rows)
    updated_html = re.sub(
        r"WORKS.*?(\d+)\s*條真實作品",
        f'WORKS <span class="font-serif italic font-normal text-ash" data-i18n="works_sub">全部 {total} 條真實作品',
        updated_html
    )

    with open(HTML_FILE, "w", encoding="utf-8") as f:
        f.write(updated_html)
    print(f"Added {len(new_rows)} new video(s). Total: {total}")

if __name__ == "__main__":
    main()
