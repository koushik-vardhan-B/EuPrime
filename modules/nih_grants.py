"""
NIH RePORTER API Integration for Grant Database Search
Searches for academic researchers with grants on relevant topics.
"""
import requests
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta


class NIHGrantSearcher:
    """
    Search NIH RePORTER for grants related to toxicology, 3D models, etc.
    API Documentation: https://api.reporter.nih.gov/
    """
    
    BASE_URL = "https://api.reporter.nih.gov/v2/projects/search"
    
    def __init__(self):
        self.session = requests.Session()
    
    def search_grants(self, 
                      keywords: List[str],
                      fiscal_years: List[int] = None,
                      limit: int = 25) -> List[Dict[str, Any]]:
        """
        Search for grants matching keywords.
        
        Args:
            keywords: List of search terms (e.g., ["liver toxicity", "3D models"])
            fiscal_years: List of fiscal years to search (default: last 2 years)
            limit: Maximum number of results
            
        Returns:
            List of grant dictionaries with PI info
        """
        # Default to last 2 fiscal years
        if fiscal_years is None:
            current_year = datetime.now().year
            fiscal_years = [current_year, current_year - 1]
        
        # Build search criteria
        search_criteria = {
            "criteria": {
                "advanced_text_search": {
                    "operator": "or",
                    "search_field": "all",
                    "search_text": " OR ".join(keywords)
                },
                "fiscal_years": fiscal_years,
                "exclude_subprojects": True
            },
            "offset": 0,
            "limit": limit,
            "sort_field": "project_start_date",
            "sort_order": "desc"
        }
        
        try:
            response = self.session.post(
                self.BASE_URL,
                json=search_criteria,
                headers={"Content-Type": "application/json"},
                timeout=30
            )
            response.raise_for_status()
            data = response.json()
            
            return self._parse_grants(data.get("results", []))
        except requests.RequestException as e:
            print(f"NIH API error: {e}")
            return []
    
    def search_liver_toxicity_grants(self, limit: int = 25) -> List[Dict[str, Any]]:
        """Search for liver toxicity related grants."""
        keywords = [
            "liver toxicity",
            "hepatotoxicity", 
            "drug-induced liver injury",
            "DILI",
            "hepatic safety"
        ]
        return self.search_grants(keywords, limit=limit)
    
    def search_3d_model_grants(self, limit: int = 25) -> List[Dict[str, Any]]:
        """Search for 3D model related grants."""
        keywords = [
            "3D cell culture",
            "organ-on-chip",
            "organoid",
            "microphysiological systems",
            "tissue engineering"
        ]
        return self.search_grants(keywords, limit=limit)
    
    def search_invitro_toxicology_grants(self, limit: int = 25) -> List[Dict[str, Any]]:
        """Search for in-vitro toxicology grants."""
        keywords = [
            "in vitro toxicology",
            "alternative testing",
            "new approach methodologies",
            "NAMs",
            "predictive toxicology"
        ]
        return self.search_grants(keywords, limit=limit)
    
    def _parse_grants(self, results: List[Dict]) -> List[Dict[str, Any]]:
        """Parse API results into standardized grant format."""
        grants = []
        
        for project in results:
            # Extract principal investigators
            pis = project.get("principal_investigators", [])
            contact_pi = next((pi for pi in pis if pi.get("is_contact_pi")), pis[0] if pis else {})
            
            # Extract organization info
            org = project.get("organization", {})
            
            # Calculate grant status
            start_date = project.get("project_start_date", "")
            end_date = project.get("project_end_date", "")
            grant_status = self._determine_grant_status(start_date, end_date)
            
            grant = {
                "project_num": project.get("project_num", ""),
                "project_title": project.get("project_title", ""),
                "abstract": project.get("abstract_text", "")[:500] if project.get("abstract_text") else "",
                
                # PI Information
                "pi_name": contact_pi.get("full_name", "Unknown"),
                "pi_first_name": contact_pi.get("first_name", ""),
                "pi_last_name": contact_pi.get("last_name", ""),
                "pi_email": contact_pi.get("email", ""),
                
                # Organization/Institution
                "institution": org.get("org_name", "Unknown"),
                "institution_city": org.get("org_city", ""),
                "institution_state": org.get("org_state", ""),
                "institution_country": org.get("org_country", "USA"),
                
                # Grant details
                "fiscal_year": project.get("fiscal_year", ""),
                "award_amount": project.get("award_amount", 0),
                "start_date": start_date,
                "end_date": end_date,
                "grant_status": grant_status,
                
                # Agency
                "agency": project.get("agency_ic_admin", {}).get("abbreviation", "NIH"),
                
                # URL
                "nih_url": f"https://reporter.nih.gov/project-details/{project.get('project_num', '')}"
            }
            grants.append(grant)
        
        return grants
    
    def _determine_grant_status(self, start_date: str, end_date: str) -> str:
        """Determine if grant is new, active, or ending soon."""
        try:
            now = datetime.now()
            
            if start_date:
                start = datetime.fromisoformat(start_date.replace("Z", "+00:00"))
                # Started within last 6 months = "New"
                if start > now - timedelta(days=180):
                    return "🆕 New Grant"
            
            if end_date:
                end = datetime.fromisoformat(end_date.replace("Z", "+00:00"))
                # Ending within 6 months = "Ending Soon"
                if end < now + timedelta(days=180):
                    return "⚠️ Ending Soon"
            
            return "✅ Active"
        except:
            return "✅ Active"
    
    def convert_grants_to_leads(self, grants: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Convert grant data to lead format for scoring."""
        leads = []
        seen_pis = set()
        
        for grant in grants:
            pi_name = grant.get("pi_name", "").strip()
            
            # Skip duplicates
            if pi_name in seen_pis or not pi_name or pi_name == "Unknown":
                continue
            seen_pis.add(pi_name)
            
            # Build location string
            location_parts = [
                grant.get("institution_city", ""),
                grant.get("institution_state", ""),
                grant.get("institution_country", "")
            ]
            location = ", ".join([p for p in location_parts if p])
            
            lead = {
                "name": pi_name,
                "title": "Principal Investigator",
                "company": grant.get("institution", "Unknown"),
                "location": location,
                "hq_location": location,  # Same for academic
                "email": grant.get("pi_email", ""),
                "phone": "",
                "summary": f"NIH Grant: {grant.get('project_title', '')[:100]}",
                "skills": ["Research", "Grant Recipient", "Academic"],
                
                # Scoring flags
                "dili_publication_last_2y": "liver" in grant.get("project_title", "").lower() or "hepato" in grant.get("project_title", "").lower(),
                "invitro_publication_last_2y": "3d" in grant.get("project_title", "").lower() or "vitro" in grant.get("project_title", "").lower(),
                "has_series_ab_funding": False,  # Academic
                "uses_invitro": True,  # Assumed from grant topic
                
                # Grant specific
                "grant_number": grant.get("project_num", ""),
                "grant_amount": grant.get("award_amount", 0),
                "grant_status": grant.get("grant_status", ""),
                "nih_url": grant.get("nih_url", ""),
                "source": "NIH RePORTER"
            }
            leads.append(lead)
        
        return leads


def get_demo_grants() -> List[Dict[str, Any]]:
    """Return demo grant data for testing."""
    return [
        {
            "project_num": "R01DK123456",
            "project_title": "3D Liver Organoids for Drug-Induced Hepatotoxicity Prediction",
            "pi_name": "Dr. John Smith",
            "institution": "Harvard Medical School",
            "institution_city": "Boston",
            "institution_state": "MA",
            "institution_country": "USA",
            "fiscal_year": 2024,
            "award_amount": 450000,
            "grant_status": "🆕 New Grant",
            "nih_url": "https://reporter.nih.gov/project-details/R01DK123456"
        },
        {
            "project_num": "R21ES789012",
            "project_title": "Microphysiological Systems for Liver Toxicity Assessment",
            "pi_name": "Dr. Jane Doe",
            "institution": "MIT",
            "institution_city": "Cambridge",
            "institution_state": "MA",
            "institution_country": "USA",
            "fiscal_year": 2024,
            "award_amount": 275000,
            "grant_status": "✅ Active",
            "nih_url": "https://reporter.nih.gov/project-details/R21ES789012"
        }
    ]
