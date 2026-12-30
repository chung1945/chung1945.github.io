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

  /* 公司名「1945 壹玖肆伍」樣式：直接繼承 h1 主標題嘅中英數字體 */
  .studio-mark-inline {{
    display: inline-flex;
    align-items: baseline;
    gap: 0.4em;
    margin-left: 1.2em;
    padding-left: 1.2em;
    border-left: 1px solid rgba(255, 255, 255, 0.2);
    font-weight: 500;
    letter-spacing: 0.14em;
    opacity: 0.85;
    white-space: nowrap;
  }}
  .studio-mark-inline .studio-zh {{
    font-weight: 500;
    letter-spacing: 0.18em;
    font-size: 0.96em;
  }}

  /* Footer 落款版權列 */
  .studio-footer-mark {{
    text-align: center;
    padding: 36px 16px 48px;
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
    // 動態讀取網頁 h1 主標題實際使用嘅字體（數字同中文都會 100% 跟足）
    const h1 = document.querySelector('h1');
    const heroFont = h1 ? getComputedStyle(h1).fontFamily : 'inherit';

    if (!document.querySelector('.studio-mark-inline')) {{
      document.querySelectorAll('p, span, div').forEach(el => {{
        if (el.children.length === 0) {{
          const txt = (el.textContent || '').toUpperCase();
          if (txt.includes('FREELANCE SENIOR COMMERCIAL COLORIST') && txt.includes('20+ YEARS')) {{
            const mark = document.createElement('span');
            mark.className = 'studio-mark-inline';
            mark.style.fontFamily = heroFont;
            mark.innerHTML = '<span>1945</span><span class="studio-zh">壹玖肆伍</span>';
            el.appendChild(mark);
          }}
        }}
      }});
    }}

    if (!document.querySelector('.studio-footer-mark') && document.body) {{
      const foot = document.createElement('div');
      foot.className = 'studio-footer-mark';
      foot.style.fontFamily = heroFont;
      foot.innerHTML = '&copy; 2026 CHUNG CHOW &nbsp;&middot;&nbsp; 1945<span class="studio-zh">壹玖肆伍</span>';
      document.body.appendChild(foot);
    }}
  }}

  function hideCardBadges() {{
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

    document.querySelectorAll('p, span, div').forEach(el => {{
      if (el.children.length === 0) {{
        const txt = el.textContent || '';
        if (txt.includes('大舞台精選') || (txt.includes('隨機抽取') && txt.includes('自訂'))) {{
          el.textContent = 'SELECTED REELS';
          el.style.letterSpacing = '0.2em';
          el.style.font
