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
     Hero 主標題專業電影級字體升級（全直身零斜體：黑體 + 宋體對比）
     ========================================================= */
  h1, .hero-headline-main {{
    font-family: "Noto Sans TC", -apple-system, BlinkMacSystemFont, sans-serif !important;
    font-style: normal !important;
    font-weight: 500 !important;
    letter-spacing: 0.06em !important;
    line-height: 1.25 !important;
  }}
  h1 span, h1 em, h1 i, .hero-headline-sub {{
    font-family: "Noto Serif TC", "Songti TC", Georgia, serif !important;
    font-style: normal !important;
    font-weight: 400 !important;
    letter-spacing: 0.1em !important;
    color: rgba(255, 255, 255, 0.78) !important;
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

  // 最終保留 6 組標語（第 2 組已換成女性 Skincare 通透膚色質感）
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
      '<span class="hero-headline-main" style="display:block;font-family:\\'Noto Sans TC\\',sans-serif;font-style:normal;font-weight:500;color:#ffffff;letter-spacing:0.06em;">' + pair[0] + '</span>' +
      '<span class="hero-headline-sub" style="display:block;font-family:\\'Noto Serif TC\\',serif;font-style:normal;font-weight:400;color:rgba(255,255,255,0.78);letter-spacing:0.1em;margin-top:0.18em;">' + pair[1] + '</span>';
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
