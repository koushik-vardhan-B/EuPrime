# 🔬 Lead Generation Agent for 3D In-Vitro Models

A Python-based web agent using Streamlit to identify, enrich, and rank business leads for the 3D in-vitro models market. Integrates with PubMed, NIH RePORTER, and Proxycurl for comprehensive lead discovery.

![Dashboard Preview](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=Streamlit&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)

## 🚀 Features

### Three-Stage Lead Processing Pipeline

#### Stage 1: Identification (Data Sources)
| Source | Description |
|--------|-------------|
| 📚 **PubMed** | Search for researchers publishing on DILI, 3D cell culture, organoids |
| 💰 **NIH RePORTER** | Find grant recipients with relevant research funding |
| 🔗 **LinkedIn** | Scan profiles like 'Director of Toxicology' (via Proxycurl) |

#### Stage 2: Enrichment
- **Contact Info**: Business email and phone numbers
- **Location Split**: Personal location vs Company HQ
- **Remote Indicator**: Shows when person is remote from HQ

#### Stage 3: Ranking (Propensity to Buy Score)

| Factor | Weight | Description |
|--------|--------|-------------|
| 🎯 Role Fit | +30 | Title contains Toxicology, Safety, Hepatic, 3D |
| 💰 Company Intent | +20 | Recent Series A/B funding |
| 🔬 Technographic | +25 | Uses in-vitro models or NAMs |
| 📍 Location | +10 | Located in Boston, Bay Area, Basel, UK hubs |
| 📄 Scientific Intent | +40 | Published DILI paper in last 2 years |

**Max Score: 125 → Normalized to 0-100%**

### Dashboard Features
- **Tabbed Interface**: PubMed and NIH Grants tabs for lead identification
- **Dynamic Search**: Filter by keywords (e.g., "Oncology", "Boston")
- **Score Threshold**: Slider to filter by minimum probability score
- **Location Split**: See Personal Location vs Company HQ
- **Action Recommendations**:
  - 🔥 **Call Now** (80%+)
  - 📧 **Email** (60-79%)
  - 📋 **Add to CRM** (40-59%)
  - 👀 **Monitor** (<40%)
- **Export**: CSV and Excel download buttons

## 📦 Installation

```bash
# Clone the repository
git clone https://github.com/koushik-vardhan-B/EuPrime.git
cd EuPrime

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or: venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt
```

## ⚙️ Configuration

1. Copy the environment template:
   ```bash
   cp .env.example .env
   ```

2. Add your API keys to `.env`:
   ```
   PROXYCURL_API_KEY=your_proxycurl_key_here
   NCBI_API_KEY=your_ncbi_key_here
   ```

### Getting API Keys

| API | Purpose | Link |
|-----|---------|------|
| **Proxycurl** | LinkedIn profile enrichment | [proxycurl.com](https://proxycurl.com) |
| **NCBI** | Higher PubMed rate limits | [NCBI Account](https://www.ncbi.nlm.nih.gov/account/) |

> **Note**: Without API keys, the app runs in **Demo Mode** with sample data.

## 🎮 Running the App

```bash
streamlit run app.py
```

The dashboard will open at `http://localhost:8501`

## 📁 Project Structure

```
├── app.py                    # Main Streamlit dashboard (3-stage pipeline)
├── config.py                 # Configuration, scoring weights, API keys
├── requirements.txt          # Python dependencies
├── .env.example              # Environment template
├── README.md                 # This file
├── modules/
│   ├── linkedin_enricher.py  # Proxycurl API integration
│   ├── pubmed_search.py      # PubMed/NCBI E-utilities integration
│   ├── nih_grants.py         # NIH RePORTER API integration (NEW)
│   ├── funding_checker.py    # Company funding verification
│   └── scoring_engine.py     # Propensity score calculator
├── data/
│   └── sample_leads.json     # 15 demo leads for testing
└── utils/
    └── helpers.py            # Utility functions
```

## 🔧 Customization

### Adjust Scoring Weights
Edit `config.py`:

```python
SCORING_WEIGHTS = {
    "role_fit": 30,
    "company_intent": 20,
    "technographic": 25,
    "location": 10,
    "scientific_intent": 40,
}
```

### Add Location Hubs
```python
LOCATION_HUBS = [
    "boston", "cambridge", "massachusetts",
    "san francisco", "bay area",
    "basel", "switzerland",
    # Add more hubs...
]
```

### Add Role Keywords
```python
ROLE_KEYWORDS = [
    "toxicology", "toxicologist",
    "safety", "preclinical",
    "3d", "in-vitro",
    # Add more keywords...
]
```

## 📊 Sample Output

### Lead Rankings Table

| Rank | Probability | Name | Title | Company | Location | HQ | Action |
|------|-------------|------|-------|---------|----------|-----|--------|
| 1 | 96% | Dr. Sarah Mitchell | Director of Toxicology | Vertex | Cambridge, MA | Boston, MA | 🔥 Call Now |
| 2 | 88% | Dr. James Chen | Head of Preclinical Safety | Moderna | Brookline, MA | Cambridge, MA | 🔥 Call Now |
| 3 | 72% | Maria Garcia | VP of Drug Development | Emulate | Boston, MA | Boston, MA | 📧 Email |

### NIH Grant Search Results

| Grant | PI | Institution | Status | Amount |
|-------|-----|-------------|--------|--------|
| R01DK123456 | Dr. John Smith | Harvard Medical School | 🆕 New | $450,000 |
| R21ES789012 | Dr. Jane Doe | MIT | ✅ Active | $275,000 |

## 🔒 Data Privacy

- LinkedIn data is fetched via Proxycurl (compliant with LinkedIn TOS)
- PubMed and NIH data are public, accessed via official APIs
- No data is stored on external servers
- API keys are stored locally in `.env` file

## 📝 License

MIT License - See LICENSE file for details.

---

Built with ❤️ for the life sciences industry | [GitHub Repository](https://github.com/koushik-vardhan-B/EuPrime)
