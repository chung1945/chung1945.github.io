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

    pattern = re.compile(r"(const RAW_VIDEOS = \[)(.*?)(\n\s*\];)", re.DOTALL)
    match = pattern.search(html)
    if not match:
        raise RuntimeError("RAW_VIDEOS block not found in index.html")

    prefix, block_content, suffix = match.group(1), match.group(2), match.group(3)

    # 讀取現有每一行影片，保留原本嘅分類、精選狀態同顯示標題
    existing_lines = {}
    for line in block_content.splitlines():
        m_id = re.search(r'\["(\d+)",', line)
        if m_id:
            existing_lines[m_id.group(1)] = line.rstrip(",")

    vimeo_list = fetch_all_vimeo_videos()

    # 安全檢查：防止 API 異常時誤刪全部影片
    if not vimeo_list:
        raise RuntimeError("Vimeo returned 0 videos; aborting sync to protect existing data.")

    new_block_lines = []
    added_count = 0
    for v in vimeo_list:
        vid = v["id"]
        if vid in existing_lines:
            new_block_lines.append(existing_lines[vid])
        else:
            cat = guess_category(v["name"])
            safe_title = v["name"].replace('"', '\\"')
            row = f'      ["{vid}", "{safe_title}", "{safe_title}", "{cat}", "{v["duration"]}", "", false, false]'
            new_block_lines.append(row)
            added_count += 1

    live_ids = {v["id"] for v in vimeo_list}
    removed_count = len(set(existing_lines.keys()) - live_ids)

    if added_count == 0 and removed_count == 0:
        print("No changes detected. Portfolio is already in sync.")
        return

    new_block = "\n" + ",\n".join(new_block_lines)
    updated_html = html[:match.start()] + prefix + new_block + suffix + html[match.end():]

    # 同步更新網頁上所有顯示總數嘅地方（例如 97 -> 96 或 98）
    total = len(new_block_lines)
    updated_html = re.sub(
        r"WORKS.*?(\d+)\s*條真實作品",
        f'WORKS <span class="font-serif italic font-normal text-ash" data-i18n="works_sub">全部 {total} 條真實作品',
        updated_html
    )
    updated_html = re.sub(
        r"(\d+)\s*Reels",
        f"{total} Reels",
        updated_html
    )
    updated_html = re.sub(
        r"瀏覽全部\s*(\d+)\s*條作品",
        f"瀏覽全部 {total} 條作品",
        updated_html
    )
    updated_html = re.sub(
        r"作品集\s*(\d+)",
        f"作品集 {total}",
        updated_html
    )
    updated_html = re.sub(
        r"Works\s*(\d+)",
        f"Works {total}",
        updated_html
    )
    updated_html = re.sub(
        r"VIMEO\s*·\s*(\d+)\s*DIRECT LINKS",
        f"VIMEO · {total} DIRECT LINKS",
        updated_html
    )

    with open(HTML_FILE, "w", encoding="utf-8") as f:
        f.write(updated_html)

    print(f"Sync complete! Added: {added_count}, Removed: {removed_count}, Total: {total}")

if __name__ == "__main__":
    main()
