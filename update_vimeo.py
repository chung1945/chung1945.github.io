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
  .auto-hidden-btn,
  .auto-hidden-play-btn,
  .auto-hidden-hint,
  .auto-hidden-badge {{
    display: none !important;
    opacity: 0 !important;
    pointer-events: none !important;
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

  function hideCardBadges() {{
    // 隱藏精選大卡片左上角嘅 SLATE #009，以及細卡片左上角 #001 同右下角時間 00:30
    document.querySelectorAll('span, div').forEach(el => {{
      if (el.children.length === 0) {{
        const txt = (el.textContent || '').trim();
        if (/^(?:SLATE\\s*)?#\\d{{2,4}}$/i.test(txt) \vert{}\vert{} /^\\d{{1,2}}:\\d{{2}}$/.test(txt)) {{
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
        if (isRound && rect.width >= 32 && rect.width <= 16
