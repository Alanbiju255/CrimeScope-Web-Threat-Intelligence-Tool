# 🛡️ CrimeScope — Web Threat Intelligence Tool

> An educational web threat analyzer built with Python, Streamlit, scikit-learn, BeautifulSoup, and Plotly.  
> Analyze URLs and page content for structural threat signals and crime-related keywords — with fully interactive dark-themed charts.

![Python](https://img.shields.io/badge/Python-3.10%2B-22d3ee?style=flat-square&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.x-ff4b4b?style=flat-square&logo=streamlit&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-RandomForest-f97316?style=flat-square&logo=scikitlearn&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-Interactive_Charts-6366f1?style=flat-square&logo=plotly&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-10b981?style=flat-square)

---

## 📸 Overview

CrimeScope has two analysis modes:

| Mode | What it does |
|---|---|
| 🔗 **Analyze URL** | Extracts structural URL features, runs ML classification, scrapes live page, and scores content for crime keywords |
| 🔍 **Keyword Search** | Searches DuckDuckGo, reaches each result site, and performs full content analysis per page |

All results are rendered as interactive **Plotly charts** on a custom dark cyber-security themed UI.

---

## ✨ Features

### 🔗 URL Analysis
- Extracts **7 structural features** from any URL:
  - URL length, dot count, `@` presence, subdomain depth, path length, special characters, IP-based hostname
- Runs a **Random Forest classifier** to predict: `Safe` / `Suspicious` / `Malicious`
- Displays model confidence as a **gauge chart** and **progress bar**
- Renders features as a **radar chart** and **bar chart**
- Live-scrapes the page and returns title, meta description, and all body text

### 🔍 Keyword Search Mode
- Accepts any keyword query (e.g. `buy fake passport`, `dark web drugs`)
- Hits **DuckDuckGo HTML** — no API key required
- Reaches each result page and scrapes live content
- Runs full crime keyword analysis per site
- Shows per-result **pie charts**, **risk badges**, and **keyword hit tables**

### 📊 Content Analysis
Scans page text for keywords across 4 crime categories:

| Category | Icon | Example Keywords |
|---|---|---|
| Sexual Crimes & Nudity | 🔞 | porn, escort, trafficking, nude |
| Financial Fraud | 💳 | lottery, phishing, crypto, payout |
| Cyber Bullying / Hate | ⚠️ | hate, threat, harassment, doxx |
| Illegal Goods | 🚫 | drugs, weapons, counterfeit, hitman |

Risk scoring: `Safe` → `Low Risk` → `Medium Risk` → `High Risk`

### 🎨 UI & Charts
- Full **dark cyber-security theme** with custom CSS
- `JetBrains Mono` + `Outfit` font pairing
- Custom card components, badge system, stat strip
- **Plotly charts**: confidence gauge, feature radar, risk donut, category pie, horizontal keyword bar
- Sidebar mode switcher, page links viewer, raw text expander

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10+
- pip

### Installation

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/crimescope.git
cd crimescope

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
streamlit run app.py
```

The app will open at `http://localhost:8501`

---

## 📦 Requirements

```txt
streamlit
requests
beautifulsoup4
scikit-learn
numpy
pandas
plotly
```

Or install all at once:

```bash
pip install streamlit requests beautifulsoup4 scikit-learn numpy pandas plotly
```

---

## 🗂️ Project Structure

```
crimescope/
│
├── app.py              # Main Streamlit application
├── requirements.txt    # Python dependencies
└── README.md           # You are here
```

---

## 🧠 How It Works

### URL Feature Extraction
Seven structural signals are extracted from every URL and passed into the classifier:

```python
features = {
    "url_length":        len(url),
    "num_dots":          url.count("."),
    "has_at":            int("@" in url),
    "num_subdomains":    subdomain_count,
    "path_length":       len(parsed.path),
    "num_special_chars": count of [_ - ? = & % +],
    "is_ip":             1 if hostname is raw IP else 0,
}
```

### ML Model
A `RandomForestClassifier` (100 estimators) predicts one of three classes:
- `0` → Safe
- `1` → Suspicious  
- `2` → Malicious

> ⚠️ The current model trains on **synthetic data** for demonstration. Replace with a labeled real-world dataset (e.g. [PhishTank](https://www.phishtank.com/), [URLhaus](https://urlhaus.abuse.ch/)) for production use.

### Content Risk Scoring
Each keyword match contributes `+5` to a cumulative score:

```
score > 50  →  High Risk   🔴
score > 10  →  Medium Risk 🟠
score > 0   →  Low Risk    🟡
score = 0   →  Safe        🟢
```

### Keyword Search
Uses DuckDuckGo's HTML endpoint (no API key needed):

```
https://html.duckduckgo.com/html/?q=<query>
```

Results are parsed with BeautifulSoup, then each result URL is scraped and analyzed independently.

---

## ⚠️ Limitations & Disclaimer

- **The ML model is a baseline** trained on random synthetic data. It is not calibrated for real threat detection.
- Some websites **block scraping** — fetch errors are expected and handled gracefully.
- DuckDuckGo may **rate-limit** repeated searches.
- This tool is for **educational and research purposes only**. Do not use it as the sole basis for any security decision.
- The keyword list is intentionally broad and may produce false positives on legitimate sites.

---

## 🛣️ Roadmap / Ideas

- [ ] Replace synthetic training data with a real phishing/malware URL dataset
- [ ] Add WHOIS lookup for domain age and registrar info
- [ ] SSL certificate validation check
- [ ] Export analysis report as PDF
- [ ] Save scan history to SQLite
- [ ] Add VirusTotal API integration
- [ ] Docker container for easy deployment

---

## 🤝 Contributing

Pull requests are welcome! For major changes, please open an issue first to discuss what you'd like to change.

1. Fork the repo
2. Create your feature branch (`git checkout -b feature/my-feature`)
3. Commit your changes (`git commit -m 'Add my feature'`)
4. Push to the branch (`git push origin feature/my-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License. See [`LICENSE`](LICENSE) for details.

---

## 🙏 Acknowledgements

- [Streamlit](https://streamlit.io/) — for making Python web apps effortless
- [scikit-learn](https://scikit-learn.org/) — Random Forest implementation
- [BeautifulSoup](https://www.crummy.com/software/BeautifulSoup/) — HTML parsing
- [Plotly](https://plotly.com/python/) — interactive chart library
- [DuckDuckGo](https://duckduckgo.com/) — privacy-respecting search used for keyword mode
- [JetBrains Mono](https://www.jetbrains.com/lp/mono/) + [Outfit](https://fonts.google.com/specimen/Outfit) — typography

---

<p align="center">
  Built for learning · Not for production security use · Educational demo only
</p>
