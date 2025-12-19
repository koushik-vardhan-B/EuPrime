"""
Configuration for Lead Generation Agent
"""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# API Configuration
PROXYCURL_API_KEY = os.getenv("PROXYCURL_API_KEY", "")
NCBI_API_KEY = os.getenv("NCBI_API_KEY", "")

# Scoring Weights (can be customized)
SCORING_WEIGHTS = {
    "role_fit": 30,
    "company_intent": 20,
    "technographic": 25,
    "location": 10,
    "scientific_intent": 40,
}

# Role keywords that indicate high fit
ROLE_KEYWORDS = [
    "toxicology", "toxicologist",
    "safety", "preclinical",
    "3d", "in-vitro", "invitro",
    "director", "head", "vp", "chief",
    "drug development", "adme",
]

# Technology keywords for technographic scoring
TECH_KEYWORDS = [
    "in-vitro", "invitro", "in vitro",
    "organ-on-chip", "organoid",
    "3d model", "3d culture",
    "nam", "new approach methodology",
    "microphysiological", "mps",
]

# Location hubs (biotech/pharma clusters)
LOCATION_HUBS = [
    "boston", "cambridge", "massachusetts",
    "san francisco", "bay area", "south san francisco",
    "san diego",
    "basel", "switzerland",
    "london", "cambridge uk",
    "new jersey", "new york",
    "research triangle", "raleigh", "durham",
]

# Scientific keywords for DILI/liver toxicity research
SCIENTIFIC_KEYWORDS = [
    "dili", "drug-induced liver injury",
    "hepatotoxicity", "liver toxicity",
    "hepatocyte", "liver model",
]

# Known funded companies (curated list for demo)
FUNDED_COMPANIES = [
    "moderna", "regeneron", "vertex", "biogen",
    "genentech", "amgen", "gilead", "abbvie",
    "novartis", "roche", "pfizer", "merck",
    "eli lilly", "astrazeneca", "bristol-myers",
    "takeda", "sanofi", "gsk", "bayer",
    "emulate", "mimetas", "tissuse", "cn bio",
    "organovo", "insphero", "hubrecht organoid",
]

# Demo mode flag
DEMO_MODE = not bool(PROXYCURL_API_KEY)
