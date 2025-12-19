# 🔬 Lead Generation Agent for 3D In-Vitro Models

A Python-based web agent using Streamlit and the Proxycurl API to identify, enrich, and rank business leads for the 3D in-vitro models market.

![Dashboard Preview](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=Streamlit&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)

## 🚀 Features

### Three-Stage Lead Processing
1. **Identification**: Scan LinkedIn and PubMed for profiles like 'Director of Toxicology' or 'Head of Preclinical Safety'
2. **Enrichment**: Find business email, phone number, and distinguish between personal location and company HQ
3. **Ranking**: Propensity to Buy score (0-100) based on weighted factors

### Scoring System

| Factor | Weight | Description |
|--------|--------|-------------|
| 🎯 Role Fit | +30 | Title contains Toxicology, Safety, or 3D |
| 💰 Company Intent | +20 | Recent Series A/B funding |
| 🔬 Technographic | +25 | Uses in-vitro models or NAMs |
| 📍 Location | +10 | Located in Boston, Bay Area, or Basel |
| 📄 Scientific Intent | +40 | Published DILI paper in last 2 years |

### Dashboard Features
- Dynamic, searchable table with all lead data
- Keyword filtering (e.g., "Oncology", "Boston")
- Score threshold slider
- Location split visualization (Personal vs HQ)
- Score breakdown for each lead
- CSV export functionality

## 📦 Installation

```bash
# Clone or navigate to the project
cd /home/koushikvardhan/Desktop/Assing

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
   NCBI_API_KEY=your_ncbi_key_here  # Optional
   ```

### Getting API Keys

- **Proxycurl**: Sign up at [proxycurl.com](https://proxycurl.com) for LinkedIn data enrichment
- **NCBI**: Get a free key at [NCBI Account](https://www.ncbi.nlm.nih.gov/account/) for higher PubMed rate limits

> **Note**: Without API keys, the app runs in **Demo Mode** with sample data.

## 🎮 Running the App

```bash
cd /home/koushikvardhan/Desktop/Assing
streamlit run app.py
```

The dashboard will open at `http://localhost:8501`

## 📁 Project Structure

```
├── app.py                    # Main Streamlit dashboard
├── config.py                 # Configuration and API keys
├── requirements.txt          # Python dependencies
├── .env.example              # Environment template
├── README.md                 # This file
├── modules/
│   ├── linkedin_enricher.py  # Proxycurl API integration
│   ├── pubmed_search.py      # PubMed/NCBI integration
│   ├── funding_checker.py    # Company funding checks
│   └── scoring_engine.py     # Propensity score calculator
├── data/
│   └── sample_leads.json     # Demo data
└── utils/
    └── helpers.py            # Utility functions
```

## 🔧 Customization

### Adjust Scoring Weights
Edit `config.py` to modify the scoring weights:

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
Add biotech clusters to `LOCATION_HUBS` in `config.py`:

```python
LOCATION_HUBS = [
    "boston", "cambridge",
    "san francisco", "bay area",
    # Add more hubs...
]
```

### Extend Role Keywords
Add job title keywords to `ROLE_KEYWORDS` in `config.py`:

```python
ROLE_KEYWORDS = [
    "toxicology", "safety",
    "3d", "in-vitro",
    # Add more keywords...
]
```

## 📊 Sample Output

The dashboard displays leads ranked by propensity score:

| Rank | Score | Name | Title | Company | Location | HQ |
|------|-------|------|-------|---------|----------|-----|
| 1 | 🔥 96 | Dr. Sarah Mitchell | Director of Toxicology | Vertex | Cambridge, MA | Boston, MA |
| 2 | 🔥 88 | Dr. James Chen | Head of Preclinical Safety | Moderna | Brookline, MA | Cambridge, MA |
| 3 | ⭐ 72 | Maria Garcia | VP of Drug Development | Emulate | Boston, MA | Boston, MA |

## 🔒 Data Privacy

- LinkedIn data is fetched via Proxycurl (compliant with LinkedIn TOS)
- PubMed data is public and accessed via official NCBI E-utilities
- No data is stored on external servers
- API keys are stored locally in `.env` file

## 📝 License

MIT License - See LICENSE file for details.

---

Built with ❤️ for the life sciences industry
