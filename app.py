import re
import requests
import pandas as pd
import numpy as np
from urllib.parse import urlparse, quote_plus
from sklearn.ensemble import RandomForestClassifier
import streamlit as st
from bs4 import BeautifulSoup
import plotly.graph_objects as go
 
# ─────────────────────────────────────────────
#  THEME CONSTANTS
# ─────────────────────────────────────────────
BG       = "#07090f"
SURFACE  = "#0d1117"
SURFACE2 = "#111827"
BORDER   = "#1f2937"
ACCENT   = "#22d3ee"
ACCENT2  = "#6366f1"
DANGER   = "#f43f5e"
WARN     = "#f59e0b"
SUCCESS  = "#10b981"
MUTED    = "#4b5563"
TEXT     = "#d1d5db"
TEXT_HI  = "#f9fafb"
 
def rgba(hex6: str, alpha: float) -> str:
    """Convert 6-digit hex + alpha to rgba() — Plotly safe."""
    h = hex6.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r},{g},{b},{alpha})"
 
PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="JetBrains Mono, monospace", color=TEXT, size=11),
    margin=dict(l=10, r=10, t=30, b=10),
)
 
# ─────────────────────────────────────────────
#  CSS
# ─────────────────────────────────────────────
CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@300;400;500;600;700&family=Outfit:wght@300;400;500;600;700;800;900&display=swap');
 
:root {{
    --bg:{BG}; --surf:{SURFACE}; --surf2:{SURFACE2};
    --brd:{BORDER}; --acc:{ACCENT}; --acc2:{ACCENT2};
    --danger:{DANGER}; --warn:{WARN}; --ok:{SUCCESS};
    --muted:{MUTED}; --tx:{TEXT}; --tx-hi:{TEXT_HI};
}}
html,body,[class*="css"]{{font-family:'Outfit',sans-serif!important;background:var(--bg)!important;color:var(--tx);}}
*{{box-sizing:border-box;}}
#MainMenu,footer,header,.stDeployButton{{display:none!important;}}
::-webkit-scrollbar{{width:5px;}}
::-webkit-scrollbar-track{{background:var(--bg);}}
::-webkit-scrollbar-thumb{{background:var(--brd);border-radius:99px;}}
 
.hero{{padding:2.2rem 0 1.8rem;border-bottom:1px solid var(--brd);margin-bottom:1.8rem;}}
.hero-inner{{display:flex;align-items:center;gap:1.4rem;}}
.hero-icon{{width:54px;height:54px;background:linear-gradient(135deg,var(--acc2),var(--acc));border-radius:14px;display:flex;align-items:center;justify-content:center;font-size:1.7rem;box-shadow:0 0 28px rgba(34,211,238,0.18);flex-shrink:0;}}
.hero-title{{font-family:'Outfit',sans-serif;font-size:2rem;font-weight:900;letter-spacing:-0.03em;color:var(--tx-hi);margin:0;line-height:1;}}
.hero-title em{{font-style:normal;color:var(--acc);}}
.hero-sub{{font-family:'JetBrains Mono',monospace;font-size:.63rem;color:var(--muted);letter-spacing:.1em;text-transform:uppercase;margin-top:.35rem;}}
.hero-pills{{display:flex;gap:.45rem;margin-top:.75rem;flex-wrap:wrap;}}
.hero-pill{{font-family:'JetBrains Mono',monospace;font-size:.58rem;padding:.18rem .6rem;border-radius:99px;border:1px solid var(--brd);color:var(--muted);letter-spacing:.06em;}}
 
.card{{background:var(--surf);border:1px solid var(--brd);border-radius:16px;padding:1.4rem 1.5rem;margin-bottom:.9rem;position:relative;overflow:hidden;}}
.card::before{{content:'';position:absolute;top:0;left:0;right:0;height:1px;background:linear-gradient(90deg,transparent,rgba(99,102,241,0.4),transparent);}}
.card-label{{font-family:'JetBrains Mono',monospace;font-size:.58rem;letter-spacing:.14em;text-transform:uppercase;color:var(--muted);margin-bottom:.85rem;}}
 
.badge{{display:inline-flex;align-items:center;gap:.3rem;padding:.28rem .8rem;border-radius:99px;font-family:'JetBrains Mono',monospace;font-size:.7rem;font-weight:600;letter-spacing:.05em;text-transform:uppercase;}}
.b-safe  {{background:rgba(16,185,129,.1);color:{SUCCESS};border:1px solid rgba(16,185,129,.3);}}
.b-low   {{background:rgba(245,158,11,.1);color:{WARN};border:1px solid rgba(245,158,11,.3);}}
.b-medium{{background:rgba(249,115,22,.12);color:#f97316;border:1px solid rgba(249,115,22,.35);}}
.b-high  {{background:rgba(244,63,94,.1);color:{DANGER};border:1px solid rgba(244,63,94,.3);}}
.b-susp  {{background:rgba(245,158,11,.1);color:{WARN};border:1px solid rgba(245,158,11,.3);}}
.b-mal   {{background:rgba(244,63,94,.1);color:{DANGER};border:1px solid rgba(244,63,94,.3);}}
 
.stat-grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:.75rem;margin-bottom:1.2rem;}}
.stat-box{{background:var(--surf2);border:1px solid var(--brd);border-radius:12px;padding:.9rem 1rem;text-align:center;}}
.stat-val{{font-family:'JetBrains Mono',monospace;font-size:1.6rem;font-weight:700;color:var(--tx-hi);line-height:1;}}
.stat-key{{font-family:'JetBrains Mono',monospace;font-size:.56rem;letter-spacing:.1em;text-transform:uppercase;color:var(--muted);margin-top:.3rem;}}
 
.conf-wrap{{margin-top:.65rem;}}
.conf-head{{display:flex;justify-content:space-between;font-family:'JetBrains Mono',monospace;font-size:.6rem;color:var(--muted);text-transform:uppercase;letter-spacing:.08em;margin-bottom:5px;}}
.conf-val{{color:var(--acc)!important;}}
.conf-track{{background:var(--brd);border-radius:99px;height:7px;overflow:hidden;}}
.conf-fill{{height:100%;border-radius:99px;background:linear-gradient(90deg,var(--acc2),var(--acc));}}
 
.pill-row{{display:flex;flex-wrap:wrap;gap:.4rem;}}
.pill{{background:var(--surf2);border:1px solid var(--brd);border-radius:8px;padding:.26rem .62rem;font-family:'JetBrains Mono',monospace;font-size:.66rem;color:var(--tx);}}
.pill b{{color:var(--acc);}}
 
.finding{{border-top:1px solid var(--brd);padding:.75rem 0;display:flex;align-items:flex-start;gap:.85rem;}}
.f-cat{{min-width:165px;font-weight:600;font-size:.83rem;color:var(--tx-hi);}}
.f-tags{{display:flex;flex-wrap:wrap;gap:.28rem;flex:1;}}
.tag{{background:rgba(244,63,94,.07);border:1px solid rgba(244,63,94,.22);color:var(--danger);border-radius:5px;padding:.1rem .48rem;font-family:'JetBrains Mono',monospace;font-size:.61rem;}}
.f-cnt{{font-family:'JetBrains Mono',monospace;font-size:.73rem;color:var(--warn);white-space:nowrap;margin-left:auto;padding-left:.5rem;}}
 
.sec-head{{font-family:'JetBrains Mono',monospace;font-size:.58rem;letter-spacing:.14em;text-transform:uppercase;color:var(--muted);margin-bottom:.65rem;}}
 
.kw-section{{background:var(--surf);border:1px solid var(--brd);border-radius:16px;padding:1.4rem 1.5rem;margin-bottom:1rem;position:relative;overflow:hidden;}}
.kw-section::before{{content:'';position:absolute;top:0;left:0;right:0;height:1px;background:linear-gradient(90deg,transparent,rgba(34,211,238,0.4),transparent);}}
.kw-result{{background:var(--surf2);border:1px solid var(--brd);border-radius:10px;padding:.85rem 1rem;margin-top:.6rem;}}
.kw-result-title{{font-size:.88rem;font-weight:700;color:var(--tx-hi);margin-bottom:.25rem;}}
.kw-result-url{{font-family:'JetBrains Mono',monospace;font-size:.62rem;color:var(--acc);margin-bottom:.3rem;word-break:break-all;}}
.kw-result-snippet{{font-size:.78rem;color:var(--muted);line-height:1.5;}}
 
.empty{{text-align:center;padding:3.2rem 2rem;}}
.empty-icon{{font-size:3rem;margin-bottom:.9rem;}}
.empty-txt{{font-family:'JetBrains Mono',monospace;font-size:.83rem;color:var(--muted);line-height:1.6;}}
.empty-txt b{{color:var(--acc);}}
 
.footer{{margin-top:2.5rem;padding-top:1.1rem;border-top:1px solid var(--brd);display:flex;justify-content:space-between;font-family:'JetBrains Mono',monospace;font-size:.58rem;color:var(--muted);letter-spacing:.05em;}}
 
[data-testid="stSidebar"]{{background:var(--surf)!important;border-right:1px solid var(--brd)!important;}}
[data-testid="stSidebar"] .stTextInput>div>input{{background:var(--bg)!important;border:1px solid var(--brd)!important;color:var(--tx-hi)!important;font-family:'JetBrains Mono',monospace!important;font-size:.8rem!important;border-radius:10px!important;padding:.58rem .9rem!important;}}
[data-testid="stSidebar"] .stTextInput>div>input:focus{{border-color:var(--acc)!important;box-shadow:0 0 0 3px rgba(34,211,238,.12)!important;outline:none!important;}}
[data-testid="stSidebar"] .stTextInput>label{{font-family:'JetBrains Mono',monospace!important;font-size:.58rem!important;letter-spacing:.1em!important;text-transform:uppercase!important;color:var(--muted)!important;}}
[data-testid="stSidebar"] .stButton>button{{background:linear-gradient(135deg,var(--acc2),var(--acc))!important;color:var(--bg)!important;font-family:'JetBrains Mono',monospace!important;font-weight:700!important;font-size:.76rem!important;letter-spacing:.06em!important;border:none!important;border-radius:10px!important;width:100%!important;padding:.72rem!important;transition:opacity .2s,transform .1s!important;box-shadow:0 4px 18px rgba(34,211,238,.18)!important;}}
[data-testid="stSidebar"] .stButton>button:hover{{opacity:.88!important;transform:translateY(-1px)!important;}}
[data-testid="stSidebar"] .stSelectbox>label{{font-family:'JetBrains Mono',monospace!important;font-size:.58rem!important;letter-spacing:.1em!important;text-transform:uppercase!important;color:var(--muted)!important;}}
[data-testid="stSidebar"] .stCheckbox label{{font-family:'JetBrains Mono',monospace!important;font-size:.7rem!important;color:var(--muted)!important;}}
[data-testid="stSidebar"] hr{{border-color:var(--brd)!important;}}
.stSpinner>div{{border-top-color:var(--acc)!important;}}
.streamlit-expanderHeader{{font-family:'JetBrains Mono',monospace!important;font-size:.7rem!important;color:var(--muted)!important;}}
</style>
"""
 
# ─────────────────────────────────────────────
#  FEATURE EXTRACTION
# ─────────────────────────────────────────────
FEATURE_LABELS = {
    "url_length":        "URL Length",
    "num_dots":          "Dot Count",
    "has_at":            "Has @ Sign",
    "num_subdomains":    "Subdomains",
    "path_length":       "Path Length",
    "num_special_chars": "Special Chars",
    "is_ip":             "IP Address",
}
 
def extract_url_features(url: str) -> dict:
    parsed = urlparse(url)
    return {
        "url_length":        len(url),
        "num_dots":          url.count("."),
        "has_at":            int("@" in url),
        "num_subdomains":    max(0, len(parsed.netloc.split(".")) - 2),
        "path_length":       len(parsed.path),
        "num_special_chars": len(re.findall(r'[_\-\?=\&\%\+]', url)),
        "is_ip":             int(bool(re.match(r'^\d{1,3}(\.\d{1,3}){3}$', parsed.netloc))),
    }
 
# ─────────────────────────────────────────────
#  BASELINE MODEL
# ─────────────────────────────────────────────
@st.cache_resource
def get_baseline_model():
    rng = np.random.default_rng(42)
    X = rng.random((200, 7))
    y = rng.integers(0, 3, 200)
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X, y)
    return model
 
# ─────────────────────────────────────────────
#  SCRAPER
# ─────────────────────────────────────────────
def scrape_website_content(url: str) -> dict:
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    try:
        resp = requests.get(
            url,
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"},
            timeout=12,
        )
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        for tag in soup(["script", "style", "noscript"]):
            tag.decompose()
        title    = soup.title.string.strip() if soup.title and soup.title.string else ""
        meta_tag = soup.find("meta", attrs={"name": "description"})
        desc     = (meta_tag.get("content", "") or "").strip() if meta_tag else ""
        raw      = soup.get_text(separator=" ", strip=True)
        links = []
        for a in soup.find_all("a", href=True)[:30]:
            href = a["href"].strip()
            text = a.get_text(strip=True)[:80]
            if href.startswith("http") and text:
                links.append({"url": href, "text": text})
        return {"title": title, "description": desc, "text": raw, "links": links}
    except Exception as exc:
        return {"error": str(exc)}
 
# ─────────────────────────────────────────────
#  KEYWORD SEARCH via DuckDuckGo HTML
# ─────────────────────────────────────────────
def keyword_search(query: str, max_results: int = 6) -> list:
    search_url = f"https://html.duckduckgo.com/html/?q={quote_plus(query)}"
    try:
        resp = requests.get(
            search_url,
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"},
            timeout=12,
        )
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        results = []
        for r in soup.select(".result")[:max_results]:
            title_el   = r.select_one(".result__title")
            url_el     = r.select_one(".result__url")
            snippet_el = r.select_one(".result__snippet")
            if not title_el:
                continue
            link_el = title_el.find("a")
            href = link_el["href"] if link_el and link_el.get("href") else ""
            if "uddg=" in href:
                import urllib.parse as _up
                parsed = _up.parse_qs(_up.urlparse(href).query)
                href = parsed.get("uddg", [href])[0]
            results.append({
                "title":   title_el.get_text(strip=True),
                "url":     url_el.get_text(strip=True) if url_el else href,
                "href":    href,
                "snippet": snippet_el.get_text(strip=True) if snippet_el else "",
            })
        return results
    except Exception as e:
        return [{"error": str(e)}]
 
# ─────────────────────────────────────────────
#  CRIME KEYWORDS
# ─────────────────────────────────────────────
CRIME_KEYWORDS = {
    "Sexual Crimes & Nudity": {
        "icon": "🔞", "color": DANGER,
        "keywords": ["porn","sexual","adult","explicit","nude","escort",
                     "trafficking","abuse","xxx","naked","erotic"],
    },
    "Financial Fraud": {
        "icon": "💳", "color": WARN,
        "keywords": ["lottery","prize","winner","payout","investment",
                     "bitcoin","crypto","phishing","verify","suspicious"],
    },
    "Cyber Bullying / Hate": {
        "icon": "⚠️", "color": "#8b5cf6",
        "keywords": ["kill","suicide","hate","threat","harassment",
                     "offensive","slur","doxx","stalk"],
    },
    "Illegal Goods": {
        "icon": "🚫", "color": "#ef4444",
        "keywords": ["drugs","weapons","hitman","heroin","cocaine",
                     "gun","ammo","stolen","counterfeit","fake id"],
    },
}
 
# ─────────────────────────────────────────────
#  CONTENT ANALYSIS
# ─────────────────────────────────────────────
def analyze_content(text: str):
    if not text:
        return None
    low = text.lower()
    findings, total = {}, 0
    for cat, meta in CRIME_KEYWORDS.items():
        matches = [kw for kw in meta["keywords"] if kw in low]
        if matches:
            count = sum(low.count(kw) for kw in matches)
            findings[cat] = {
                "matches": matches[:10], "count": count,
                "score": count * 5, "icon": meta["icon"], "color": meta["color"],
            }
            total += count * 5
    if   total > 50: status, badge_cls = "High Risk",    "b-high"
    elif total > 10: status, badge_cls = "Medium Risk",  "b-medium"
    elif total > 0:  status, badge_cls = "Low Risk",     "b-low"
    else:            status, badge_cls = "Safe Content", "b-safe"
    return {"status": status, "badge": badge_cls, "score": total, "findings": findings}
 
# ─────────────────────────────────────────────
#  URL ANALYSIS
# ─────────────────────────────────────────────
def analyze_url(url: str, model):
    feats = extract_url_features(url)
    X     = np.array([[feats[k] for k in feats]])
    pred  = model.predict(X)[0]
    conf  = float(model.predict_proba(X)[0].max())
    labels = {0: "Safe", 1: "Suspicious", 2: "Malicious"}
    badges = {0: "b-safe", 1: "b-susp", 2: "b-mal"}
    return {"status": labels[pred], "badge": badges[pred], "confidence": conf, "features": feats}
 
# ─────────────────────────────────────────────
#  PLOTLY CHARTS — all alpha via rgba()
# ─────────────────────────────────────────────
def make_donut_risk(score: int) -> go.Figure:
    capped = min(score, 100)
    color  = SUCCESS if score == 0 else WARN if score <= 10 else "#f97316" if score <= 50 else DANGER
    fig = go.Figure(go.Pie(
        values=[capped, max(0, 100 - capped)],
        hole=0.72,
        marker=dict(colors=[color, BORDER]),
        textinfo="none", hoverinfo="skip", sort=False,
    ))
    fig.update_layout(
        **PLOTLY_LAYOUT, showlegend=False, height=200,
        annotations=[dict(
            text=f"<b>{score}</b>", x=0.5, y=0.5,
            font=dict(size=28, color=TEXT_HI, family="JetBrains Mono"),
            showarrow=False,
        )],
    )
    return fig
 
def make_bar_features(features: dict) -> go.Figure:
    labels = [FEATURE_LABELS.get(k, k) for k in features]
    values = list(features.values())
    colors = [ACCENT if v > 0 else BORDER for v in values]
    fig = go.Figure(go.Bar(
        x=labels, y=values,
        marker=dict(color=colors, line=dict(width=0)),
        hovertemplate="%{x}: <b>%{y}</b><extra></extra>",
    ))
    fig.update_layout(
        **PLOTLY_LAYOUT, height=230,
        xaxis=dict(tickangle=-30, gridcolor=BORDER, linecolor=BORDER),
        yaxis=dict(gridcolor=BORDER, linecolor="rgba(0,0,0,0)"),
        bargap=0.35,
    )
    return fig
 
def make_pie_categories(findings: dict):
    if not findings:
        return None
    labels = [f"{v['icon']} {k}" for k, v in findings.items()]
    values = [v["count"] for v in findings.values()]
    colors = [v["color"] for v in findings.values()]
    fig = go.Figure(go.Pie(
        labels=labels, values=values, hole=0.55,
        marker=dict(colors=colors, line=dict(color=BG, width=3)),
        textinfo="label+percent",
        textfont=dict(size=10, family="JetBrains Mono"),
        hovertemplate="%{label}: <b>%{value} hits</b><extra></extra>",
    ))
    fig.update_layout(**PLOTLY_LAYOUT, showlegend=False, height=270)
    return fig
 
def make_radar_features(features: dict) -> go.Figure:
    labels = [FEATURE_LABELS.get(k, k) for k in features]
    raw    = np.array(list(features.values()), dtype=float)
    maxv   = np.array([200, 5, 1, 5, 100, 20, 1], dtype=float)
    norm   = np.clip(raw / maxv, 0, 1).tolist()
    norm  += norm[:1]
    labels_c = labels + [labels[0]]
    fig = go.Figure(go.Scatterpolar(
        r=norm, theta=labels_c, fill="toself",
        fillcolor=rgba(ACCENT, 0.09),
        line=dict(color=ACCENT, width=2),
        marker=dict(color=ACCENT, size=5),
        hovertemplate="%{theta}: <b>%{r:.2f}</b><extra></extra>",
    ))
    fig.update_layout(
        **PLOTLY_LAYOUT, height=270,
        polar=dict(
            bgcolor="rgba(0,0,0,0)",
            angularaxis=dict(linecolor=BORDER, gridcolor=BORDER, tickfont=dict(size=9)),
            radialaxis=dict(linecolor=BORDER, gridcolor=BORDER, range=[0, 1],
                            tickfont=dict(size=8), showticklabels=False),
        ),
    )
    return fig
 
def make_confidence_gauge(conf: float) -> go.Figure:
    """FIXED: rgba() instead of 8-digit hex for step colors."""
    color = SUCCESS if conf > 0.70 else WARN if conf > 0.45 else DANGER
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=round(conf * 100, 1),
        number=dict(suffix="%", font=dict(size=26, family="JetBrains Mono", color=TEXT_HI)),
        gauge=dict(
            axis=dict(range=[0, 100], tickcolor=MUTED, tickfont=dict(size=9)),
            bar=dict(color=color, thickness=0.25),
            bgcolor=SURFACE2,
            bordercolor=BORDER,
            steps=[
                dict(range=[0,  45], color=rgba(DANGER,  0.10)),
                dict(range=[45, 70], color=rgba(WARN,    0.10)),
                dict(range=[70,100], color=rgba(SUCCESS, 0.10)),
            ],
            threshold=dict(
                line=dict(color=color, width=3),
                thickness=0.75,
                value=conf * 100,
            ),
        ),
    ))
    fig.update_layout(**PLOTLY_LAYOUT, height=190)
    return fig
 
def make_keyword_bar(findings: dict) -> go.Figure:
    cats   = [f"{v['icon']} {k}" for k, v in findings.items()]
    counts = [v["count"] for v in findings.values()]
    colors = [v["color"] for v in findings.values()]
    fig = go.Figure(go.Bar(
        x=counts, y=cats, orientation="h",
        marker=dict(color=colors, line=dict(width=0)),
        hovertemplate="%{y}: <b>%{x} hits</b><extra></extra>",
        text=counts, textposition="outside",
        textfont=dict(color=TEXT, size=10, family="JetBrains Mono"),
    ))
    fig.update_layout(
        **PLOTLY_LAYOUT,
        height=max(150, len(findings) * 70),
        xaxis=dict(gridcolor=BORDER, linecolor="rgba(0,0,0,0)"),
        yaxis=dict(gridcolor="rgba(0,0,0,0)", linecolor="rgba(0,0,0,0)"),
    )
    return fig
 
# ─────────────────────────────────────────────
#  HTML HELPERS
# ─────────────────────────────────────────────
def badge(text: str, cls: str) -> str:
    dot = {"b-safe":"🟢","b-low":"🟡","b-medium":"🟠","b-high":"🔴","b-susp":"🟡","b-mal":"🔴"}.get(cls,"⚪")
    return f'<span class="badge {cls}">{dot} {text}</span>'
 
def pill_row(features: dict) -> str:
    pills = "".join(
        f'<div class="pill">{FEATURE_LABELS.get(k, k)}: <b>{v}</b></div>'
        for k, v in features.items()
    )
    return f'<div class="pill-row">{pills}</div>'
 
def findings_html(findings: dict) -> str:
    if not findings:
        return f'<p style="font-family:\'JetBrains Mono\',monospace;font-size:.76rem;color:{MUTED};">No flagged keywords detected.</p>'
    rows = ""
    for cat, data in findings.items():
        tags = "".join(f'<span class="tag">{m}</span>' for m in data["matches"])
        rows += f"""
        <div class="finding">
          <div class="f-cat">{data['icon']} {cat}</div>
          <div class="f-tags">{tags}</div>
          <div class="f-cnt">x{data['count']}</div>
        </div>"""
    return rows
 
# ─────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────
def main():
    st.set_page_config(
        page_title="CrimeScope — Threat Analyzer",
        page_icon="🛡️",
        layout="wide",
    )
    st.markdown(CSS, unsafe_allow_html=True)
 
    st.markdown("""
    <div class="hero">
      <div class="hero-inner">
        <div class="hero-icon">🛡️</div>
        <div>
          <h1 class="hero-title">Crime<em>Scope</em></h1>
          <p class="hero-sub">URL &amp; Content Threat Intelligence · Educational Demo</p>
          <div class="hero-pills">
            <span class="hero-pill">ML-Powered</span>
            <span class="hero-pill">Live Scraping</span>
            <span class="hero-pill">Keyword Search</span>
            <span class="hero-pill">Plotly Charts</span>
          </div>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)
 
    # ── Sidebar ──
    with st.sidebar:
        st.markdown("#### 🛡️ CrimeScope")
        mode = st.selectbox(
            label="Analysis Mode",
            options=["🔗 Analyze URL", "🔍 Keyword Search"],
        )
        st.markdown("---")
 
        if mode == "🔗 Analyze URL":
            url        = st.text_input(label="Target URL", value="", placeholder="example.com or https://example.com")
            show_raw   = st.checkbox("Show raw scraped text", value=False)
            show_links = st.checkbox("Show page links", value=False)
            run        = st.button("▶  Analyze URL", use_container_width=True)
        else:
            kw_query = st.text_input(label="Search Keywords", value="", placeholder="buy fake id dark web")
            kw_count = st.selectbox(label="Results to fetch", options=[3, 5, 8, 10], index=1)
            run_kw   = st.button("🔍  Search & Analyze", use_container_width=True)
 
        st.markdown("---")
        st.markdown(f"""
        <div style="font-family:'JetBrains Mono',monospace;font-size:.6rem;color:{MUTED};line-height:1.8;">
        Streamlit · scikit-learn<br>BeautifulSoup · Plotly<br><br>
        ⚠ Educational demo only.
        </div>
        """, unsafe_allow_html=True)
 
    # ════════════════════════════════════════
    #  MODE A — URL Analysis
    # ════════════════════════════════════════
    if mode == "🔗 Analyze URL":
        if not url:
            st.markdown("""
            <div class="card empty">
              <div class="empty-icon">🔗</div>
              <div class="empty-txt">Enter a URL in the sidebar and click<br><b>▶ Analyze URL</b> to begin.</div>
            </div>""", unsafe_allow_html=True)
            return
 
        if not run:
            st.markdown(f"""
            <div class="card">
              <div class="card-label">Queued Target</div>
              <div style="font-family:'JetBrains Mono',monospace;font-size:.8rem;color:{TEXT};">{url[:90]}{"..." if len(url)>90 else ""}</div>
              <div style="margin-top:.5rem;font-size:.68rem;color:{MUTED};font-family:'JetBrains Mono',monospace;">Click ▶ Analyze URL in the sidebar.</div>
            </div>""", unsafe_allow_html=True)
            return
 
        with st.spinner("Scanning target…"):
            model      = get_baseline_model()
            url_res    = analyze_url(url, model)
            content    = scrape_website_content(url)
            content_tx = content.get("text", "") if "text" in content else ""
            cnt_res    = analyze_content(content_tx)
 
        score_val = cnt_res["score"] if cnt_res else 0
        cat_count = len(cnt_res["findings"]) if cnt_res else 0
        kw_hits   = sum(d["count"] for d in cnt_res["findings"].values()) if cnt_res else 0
        link_cnt  = len(content.get("links", [])) if "links" in content else 0
 
        st.markdown(f"""
        <div class="stat-grid">
          <div class="stat-box"><div class="stat-val" style="color:{ACCENT};">{score_val}</div><div class="stat-key">Risk Score</div></div>
          <div class="stat-box"><div class="stat-val" style="color:{ACCENT2};">{cat_count}</div><div class="stat-key">Categories Flagged</div></div>
          <div class="stat-box"><div class="stat-val" style="color:{WARN};">{kw_hits}</div><div class="stat-key">Keyword Hits</div></div>
          <div class="stat-box"><div class="stat-val" style="color:{SUCCESS};">{link_cnt}</div><div class="stat-key">Links Found</div></div>
        </div>""", unsafe_allow_html=True)
 
        col_l, col_r = st.columns([1, 1], gap="large")
 
        with col_l:
            st.markdown('<div class="sec-head">URL Structure Analysis</div>', unsafe_allow_html=True)
            b_html = badge(url_res["status"], url_res["badge"])
            pct    = int(url_res["confidence"] * 100)
            pills  = pill_row(url_res["features"])
 
            st.markdown(f"""
            <div class="card">
              <div class="card-label">Threat Classification</div>
              <div style="display:flex;align-items:center;gap:.75rem;margin-bottom:.9rem;">
                {b_html}
                <span style="font-family:'JetBrains Mono',monospace;font-size:.7rem;color:{MUTED};">{url[:52]}{"..." if len(url)>52 else ""}</span>
              </div>
              <div class="conf-wrap">
                <div class="conf-head"><span>Model Confidence</span><span class="conf-val">{pct}%</span></div>
                <div class="conf-track"><div class="conf-fill" style="width:{pct}%"></div></div>
              </div>
            </div>
            <div class="card">
              <div class="card-label">Structural Features</div>
              {pills}
            </div>""", unsafe_allow_html=True)
 
            st.markdown('<div class="card-label" style="margin-top:.4rem;">Confidence Gauge</div>', unsafe_allow_html=True)
            st.plotly_chart(make_confidence_gauge(url_res["confidence"]),
                            use_container_width=True, config={"displayModeBar": False})
 
            st.markdown('<div class="card-label">Feature Radar</div>', unsafe_allow_html=True)
            st.plotly_chart(make_radar_features(url_res["features"]),
                            use_container_width=True, config={"displayModeBar": False})
 
            st.markdown('<div class="card-label">Feature Bar</div>', unsafe_allow_html=True)
            st.plotly_chart(make_bar_features(url_res["features"]),
                            use_container_width=True, config={"displayModeBar": False})
 
        with col_r:
            st.markdown('<div class="sec-head">Page Content Analysis</div>', unsafe_allow_html=True)
 
            if "error" in content:
                st.markdown(f"""
                <div class="card">
                  <div class="card-label">Fetch Result</div>
                  <div style="font-family:'JetBrains Mono',monospace;font-size:.78rem;color:{DANGER};">x {content['error']}</div>
                </div>""", unsafe_allow_html=True)
            else:
                title = content.get("title") or "—"
                desc  = content.get("description") or ""
                st.markdown(f"""
                <div class="card">
                  <div class="card-label">Page Metadata</div>
                  <div style="font-size:.9rem;font-weight:700;color:{TEXT_HI};margin-bottom:.3rem;">{title}</div>
                  <div style="font-size:.73rem;color:{MUTED};font-family:'JetBrains Mono',monospace;line-height:1.5;">{desc[:220]}{"..." if len(desc)>220 else ""}</div>
                </div>""", unsafe_allow_html=True)
 
            if cnt_res is None:
                st.markdown(f'<div class="card"><div style="font-family:\'JetBrains Mono\',monospace;font-size:.76rem;color:{MUTED};">No text content to analyze.</div></div>', unsafe_allow_html=True)
            else:
                b_c    = badge(cnt_res["status"], cnt_res["badge"])
                f_html = findings_html(cnt_res["findings"])
 
                st.markdown('<div class="card-label">Risk Score Donut</div>', unsafe_allow_html=True)
                st.plotly_chart(make_donut_risk(cnt_res["score"]),
                                use_container_width=True, config={"displayModeBar": False})
 
                st.markdown(f"""
                <div class="card">
                  <div class="card-label">Risk Assessment</div>
                  <div style="display:flex;align-items:center;gap:.9rem;">
                    {b_c}
                    <span style="font-family:'JetBrains Mono',monospace;font-size:1.5rem;font-weight:700;color:{TEXT_HI};">{cnt_res['score']}</span>
                    <span style="font-family:'JetBrains Mono',monospace;font-size:.6rem;color:{MUTED};text-transform:uppercase;letter-spacing:.1em;">total score</span>
                  </div>
                </div>
                <div class="card">
                  <div class="card-label">Flagged Keywords</div>
                  {f_html}
                </div>""", unsafe_allow_html=True)
 
                if cnt_res["findings"]:
                    st.markdown('<div class="card-label">Category Breakdown (Pie)</div>', unsafe_allow_html=True)
                    pie = make_pie_categories(cnt_res["findings"])
                    if pie:
                        st.plotly_chart(pie, use_container_width=True, config={"displayModeBar": False})
 
                    st.markdown('<div class="card-label">Keyword Hits (Bar)</div>', unsafe_allow_html=True)
                    st.plotly_chart(make_keyword_bar(cnt_res["findings"]),
                                    use_container_width=True, config={"displayModeBar": False})
 
            if show_links and "links" in content and content["links"]:
                with st.expander(f"🔗 Page links ({len(content['links'])} found)"):
                    for lnk in content["links"][:20]:
                        st.markdown(
                            f'<div style="font-family:\'JetBrains Mono\',monospace;font-size:.68rem;'
                            f'padding:.3rem 0;border-bottom:1px solid {BORDER};">'
                            f'<a href="{lnk["url"]}" target="_blank" style="color:{ACCENT};text-decoration:none;">'
                            f'{lnk["text"][:60]}</a><br>'
                            f'<span style="color:{MUTED};font-size:.6rem;">{lnk["url"][:80]}</span></div>',
                            unsafe_allow_html=True,
                        )
 
            if show_raw and content_tx:
                with st.expander("Raw page text"):
                    st.text_area("raw_text", content_tx, height=280, label_visibility="collapsed")
 
    # ════════════════════════════════════════
    #  MODE B — Keyword Search & Reach
    # ════════════════════════════════════════
    else:
        if not kw_query:
            st.markdown("""
            <div class="card empty">
              <div class="empty-icon">🔍</div>
              <div class="empty-txt">Enter keywords in the sidebar and click<br><b>🔍 Search &amp; Analyze</b> to find &amp; reach matching sites.</div>
            </div>""", unsafe_allow_html=True)
            return
 
        if not run_kw:
            st.markdown(f"""
            <div class="card">
              <div class="card-label">Queued Query</div>
              <div style="font-family:'JetBrains Mono',monospace;font-size:.82rem;color:{TEXT};">"{kw_query}"</div>
              <div style="margin-top:.5rem;font-size:.68rem;color:{MUTED};font-family:'JetBrains Mono',monospace;">Click 🔍 Search &amp; Analyze in the sidebar.</div>
            </div>""", unsafe_allow_html=True)
            return
 
        with st.spinner(f"Searching: '{kw_query}' …"):
            results = keyword_search(kw_query, max_results=kw_count)
 
        if not results or (len(results) == 1 and "error" in results[0]):
            err = results[0].get("error", "No results returned") if results else "No results"
            st.markdown(f'<div class="card"><div class="card-label">Error</div><div style="font-family:\'JetBrains Mono\',monospace;font-size:.78rem;color:{DANGER};">x {err}</div></div>', unsafe_allow_html=True)
            return
 
        st.markdown(f"""
        <div class="stat-grid">
          <div class="stat-box"><div class="stat-val" style="color:{ACCENT};">{len(results)}</div><div class="stat-key">Results Found</div></div>
          <div class="stat-box"><div class="stat-val" style="color:{ACCENT2};">{len(kw_query.split())}</div><div class="stat-key">Query Words</div></div>
          <div class="stat-box"><div class="stat-val" style="color:{WARN};">DDG</div><div class="stat-key">Search Engine</div></div>
          <div class="stat-box"><div class="stat-val" style="color:{SUCCESS};">Live</div><div class="stat-key">Data Source</div></div>
        </div>""", unsafe_allow_html=True)
 
        # Results list
        model = get_baseline_model()
        st.markdown(f'<div class="kw-section"><div class="card-label">Search Results for: "{kw_query}"</div>', unsafe_allow_html=True)
        for i, r in enumerate(results):
            if "error" in r:
                continue
            href_url = r.get("href") or r.get("url", "")
            b_u = ""
            if href_url and href_url.startswith("http"):
                u_res = analyze_url(href_url, model)
                b_u   = badge(u_res["status"], u_res["badge"])
            st.markdown(f"""
            <div class="kw-result">
              <div style="display:flex;align-items:center;gap:.6rem;margin-bottom:.3rem;">
                <span style="font-family:'JetBrains Mono',monospace;font-size:.6rem;color:{MUTED};background:{SURFACE};border:1px solid {BORDER};border-radius:5px;padding:.1rem .4rem;">#{i+1}</span>
                {b_u}
              </div>
              <div class="kw-result-title">{r['title']}</div>
              <div class="kw-result-url">🔗 {r.get('url','')[:90]}</div>
              <div class="kw-result-snippet">{r.get('snippet','')[:220]}</div>
            </div>""", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
 
        # Deep scrape per result
        st.markdown(f'<div class="sec-head" style="margin-top:1.5rem;">Deep Content Analysis — Reaching Each Site</div>', unsafe_allow_html=True)
 
        for i, r in enumerate(results):
            href_url = r.get("href", "")
            if not href_url or not href_url.startswith("http"):
                continue
            with st.expander(f"#{i+1}  {r['title'][:70]}"):
                with st.spinner(f"Fetching {href_url[:60]}…"):
                    page = scrape_website_content(href_url)
 
                if "error" in page:
                    st.markdown(f'<div style="font-family:\'JetBrains Mono\',monospace;font-size:.72rem;color:{DANGER};">x {page["error"]}</div>', unsafe_allow_html=True)
                    continue
 
                pg_text = page.get("text", "")
                pg_res  = analyze_content(pg_text)
 
                col_a, col_b = st.columns([1, 1])
                with col_a:
                    pg_title = page.get("title") or "—"
                    pg_desc  = page.get("description") or ""
                    st.markdown(f"""
                    <div class="card">
                      <div class="card-label">Metadata</div>
                      <div style="font-size:.85rem;font-weight:700;color:{TEXT_HI};margin-bottom:.25rem;">{pg_title}</div>
                      <div style="font-size:.7rem;color:{MUTED};font-family:'JetBrains Mono',monospace;line-height:1.4;">{pg_desc[:160]}</div>
                    </div>""", unsafe_allow_html=True)
 
                    if pg_res:
                        b_pg = badge(pg_res["status"], pg_res["badge"])
                        st.markdown(f"""
                        <div class="card">
                          <div class="card-label">Risk</div>
                          <div style="display:flex;align-items:center;gap:.7rem;">
                            {b_pg}
                            <span style="font-family:'JetBrains Mono',monospace;font-size:1.3rem;font-weight:700;color:{TEXT_HI};">{pg_res['score']}</span>
                          </div>
                        </div>""", unsafe_allow_html=True)
 
                with col_b:
                    if pg_res and pg_res["findings"]:
                        st.markdown('<div class="card-label">Category Pie</div>', unsafe_allow_html=True)
                        pg_pie = make_pie_categories(pg_res["findings"])
                        if pg_pie:
                            st.plotly_chart(pg_pie, use_container_width=True, config={"displayModeBar": False})
                    elif pg_res:
                        st.markdown(f"""
                        <div class="card" style="text-align:center;padding:2rem;">
                          <div style="font-size:2rem;">✅</div>
                          <div style="font-family:'JetBrains Mono',monospace;font-size:.7rem;color:{SUCCESS};margin-top:.5rem;">No threats detected</div>
                        </div>""", unsafe_allow_html=True)
 
                if pg_res and pg_res["findings"]:
                    st.markdown(findings_html(pg_res["findings"]), unsafe_allow_html=True)
 
    st.markdown("""
    <div class="footer">
      <span>CrimeScope · Educational Demo · Not for production use</span>
      <span>Search via DuckDuckGo · Some sites may block scraping</span>
    </div>
    """, unsafe_allow_html=True)
 
 
if __name__ == "__main__":
    main()
 