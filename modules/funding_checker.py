"""
Company Funding Checker Module
Checks if companies have received Series A/B funding.
"""
from typing import Optional, Dict, Any
import sys
sys.path.append('..')
from config import FUNDED_COMPANIES


class FundingChecker:
    """
    Check company funding status.
    
    Note: Full Crunchbase/PitchBook API access requires expensive enterprise plans.
    This implementation uses a curated list of known funded companies as a fallback.
    """
    
    def __init__(self):
        # Normalize funded companies list for matching
        self.funded_companies = set(
            company.lower().strip() 
            for company in FUNDED_COMPANIES
        )
    
    def has_series_ab_funding(self, company_name: str) -> bool:
        """
        Check if company has received Series A or B funding.
        
        Args:
            company_name: Name of the company
            
        Returns:
            True if company has Series A/B funding
        """
        if not company_name:
            return False
        
        normalized_name = company_name.lower().strip()
        
        # Check against known funded companies
        for funded_company in self.funded_companies:
            if funded_company in normalized_name or normalized_name in funded_company:
                return True
        
        return False
    
    def get_funding_info(self, company_name: str) -> Optional[Dict[str, Any]]:
        """
        Get detailed funding information for a company.
        
        Args:
            company_name: Name of the company
            
        Returns:
            Dict with funding details or None
        """
        if not self.has_series_ab_funding(company_name):
            return None
        
        # Return basic info from curated list
        # In a full implementation, this would query Crunchbase API
        return {
            "company": company_name,
            "has_funding": True,
            "funding_stage": "Series A/B+",
            "source": "Curated List",
            "note": "For detailed funding data, integrate Crunchbase Pro API"
        }
    
    def is_funded_biotech(self, company_name: str) -> bool:
        """
        Check if company appears to be a funded biotech/pharma.
        Uses both funding list and name heuristics.
        
        Args:
            company_name: Name of the company
            
        Returns:
            True if company is likely a funded biotech
        """
        # Check funding list
        if self.has_series_ab_funding(company_name):
            return True
        
        # Heuristic: Check for biotech/pharma keywords in name
        biotech_keywords = [
            "therapeutics", "biosciences", "biopharma",
            "pharmaceuticals", "pharma", "biotech",
            "biologics", "genomics", "medicines"
        ]
        
        normalized = company_name.lower()
        return any(kw in normalized for kw in biotech_keywords)


# Demo funded companies with more details
DEMO_FUNDING_DATA = {
    "vertex pharmaceuticals": {
        "company": "Vertex Pharmaceuticals",
        "total_funding": "$4.2B",
        "last_round": "Public (NASDAQ: VRTX)",
        "founded": 1989,
        "hq": "Boston, MA"
    },
    "moderna": {
        "company": "Moderna",
        "total_funding": "$2.6B",
        "last_round": "Public (NASDAQ: MRNA)",
        "founded": 2010,
        "hq": "Cambridge, MA"
    },
    "emulate": {
        "company": "Emulate Inc.",
        "total_funding": "$225M",
        "last_round": "Series E",
        "founded": 2013,
        "hq": "Boston, MA"
    },
    "mimetas": {
        "company": "Mimetas",
        "total_funding": "$45M",
        "last_round": "Series B",
        "founded": 2013,
        "hq": "Leiden, Netherlands"
    }
}


def get_demo_funding_info(company_name: str) -> Optional[Dict[str, Any]]:
    """Get demo funding data for testing."""
    normalized = company_name.lower().strip()
    
    for key, data in DEMO_FUNDING_DATA.items():
        if key in normalized or normalized in key:
            return data
    
    return None
