"""
LinkedIn Profile Enrichment via Proxycurl API
"""
import requests
from typing import Optional, Dict, Any
import sys
sys.path.append('..')
from config import PROXYCURL_API_KEY, DEMO_MODE


class LinkedInEnricher:
    """Enriches lead data using Proxycurl API for LinkedIn profiles."""
    
    BASE_URL = "https://nubela.co/proxycurl/api/v2"
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or PROXYCURL_API_KEY
        self.headers = {"Authorization": f"Bearer {self.api_key}"}
    
    def get_profile(self, linkedin_url: str) -> Optional[Dict[str, Any]]:
        """
        Fetch LinkedIn profile data.
        
        Args:
            linkedin_url: Full LinkedIn profile URL
            
        Returns:
            Dict with profile data or None if failed
        """
        if DEMO_MODE or not self.api_key:
            return self._get_demo_profile(linkedin_url)
        
        try:
            response = requests.get(
                f"{self.BASE_URL}/linkedin",
                headers=self.headers,
                params={"url": linkedin_url, "use_cache": "if-present"},
                timeout=30
            )
            response.raise_for_status()
            return self._normalize_profile(response.json())
        except requests.RequestException as e:
            print(f"Error fetching profile: {e}")
            return None
    
    def get_contact_info(self, linkedin_url: str) -> Optional[Dict[str, str]]:
        """
        Fetch contact information (email, phone) for a profile.
        
        Args:
            linkedin_url: Full LinkedIn profile URL
            
        Returns:
            Dict with email and phone or None if failed
        """
        if DEMO_MODE or not self.api_key:
            return {"email": "demo@example.com", "phone": "+1-555-0100"}
        
        try:
            response = requests.get(
                f"{self.BASE_URL}/contact-api/personal-contact",
                headers=self.headers,
                params={"linkedin_profile_url": linkedin_url},
                timeout=30
            )
            response.raise_for_status()
            data = response.json()
            return {
                "email": data.get("personal_email") or data.get("work_email"),
                "phone": data.get("phone_numbers", [None])[0]
            }
        except requests.RequestException as e:
            print(f"Error fetching contact info: {e}")
            return None
    
    def get_company_info(self, company_url: str) -> Optional[Dict[str, Any]]:
        """
        Fetch company information including HQ location.
        
        Args:
            company_url: LinkedIn company page URL
            
        Returns:
            Dict with company data or None if failed
        """
        if DEMO_MODE or not self.api_key:
            return self._get_demo_company()
        
        try:
            response = requests.get(
                f"{self.BASE_URL}/linkedin/company",
                headers=self.headers,
                params={"url": company_url, "use_cache": "if-present"},
                timeout=30
            )
            response.raise_for_status()
            data = response.json()
            return {
                "name": data.get("name"),
                "industry": data.get("industry"),
                "hq_location": self._format_location(
                    data.get("hq", {}).get("city"),
                    data.get("hq", {}).get("state"),
                    data.get("hq", {}).get("country")
                ),
                "employee_count": data.get("company_size"),
                "website": data.get("website"),
                "specialties": data.get("specialties", []),
            }
        except requests.RequestException as e:
            print(f"Error fetching company info: {e}")
            return None
    
    def search_profiles(self, query: str, role: str = None, 
                        location: str = None, limit: int = 10) -> list:
        """
        Search for LinkedIn profiles matching criteria.
        Note: This is a premium Proxycurl feature.
        
        Args:
            query: Search query (e.g., company name, skill)
            role: Job title filter
            location: Location filter
            limit: Max results to return
            
        Returns:
            List of profile URLs
        """
        if DEMO_MODE or not self.api_key:
            return self._get_demo_search_results(query, limit)
        
        try:
            params = {
                "keyword": query,
                "page_size": min(limit, 100),
            }
            if role:
                params["current_role_title"] = role
            if location:
                params["region"] = location
            
            response = requests.get(
                f"{self.BASE_URL}/search/person",
                headers=self.headers,
                params=params,
                timeout=30
            )
            response.raise_for_status()
            data = response.json()
            return [p.get("linkedin_profile_url") for p in data.get("results", [])]
        except requests.RequestException as e:
            print(f"Error searching profiles: {e}")
            return []
    
    def _normalize_profile(self, data: Dict) -> Dict[str, Any]:
        """Normalize API response to standard format."""
        experiences = data.get("experiences", [])
        current_job = experiences[0] if experiences else {}
        
        return {
            "name": data.get("full_name"),
            "title": current_job.get("title", "Unknown"),
            "company": current_job.get("company", "Unknown"),
            "company_linkedin_url": current_job.get("company_linkedin_profile_url"),
            "location": data.get("city") or data.get("country"),
            "linkedin_url": data.get("public_identifier"),
            "summary": data.get("summary"),
            "skills": [s.get("name") for s in data.get("skills", [])],
        }
    
    def _format_location(self, city: str, state: str, country: str) -> str:
        """Format location components into a string."""
        parts = [p for p in [city, state, country] if p]
        return ", ".join(parts) if parts else "Unknown"
    
    def _get_demo_profile(self, linkedin_url: str) -> Dict[str, Any]:
        """Return demo profile data for testing."""
        return {
            "name": "Dr. Sarah Mitchell",
            "title": "Director of Toxicology",
            "company": "Vertex Pharmaceuticals",
            "company_linkedin_url": "https://linkedin.com/company/vertex-pharmaceuticals",
            "location": "Cambridge, MA",
            "linkedin_url": linkedin_url,
            "summary": "Leading toxicology research with 3D in-vitro models",
            "skills": ["Toxicology", "Drug Safety", "In-Vitro Models"],
        }
    
    def _get_demo_company(self) -> Dict[str, Any]:
        """Return demo company data for testing."""
        return {
            "name": "Vertex Pharmaceuticals",
            "industry": "Biotechnology",
            "hq_location": "Boston, MA, USA",
            "employee_count": "5001-10000",
            "website": "https://www.vrtx.com",
            "specialties": ["Drug Discovery", "Rare Diseases", "Gene Therapy"],
        }
    
    def _get_demo_search_results(self, query: str, limit: int) -> list:
        """Return demo search results for testing."""
        demo_profiles = [
            "https://linkedin.com/in/sarah-mitchell-toxicology",
            "https://linkedin.com/in/james-chen-safety",
            "https://linkedin.com/in/maria-garcia-preclinical",
            "https://linkedin.com/in/robert-kim-3dmodels",
            "https://linkedin.com/in/emily-johnson-invitro",
        ]
        return demo_profiles[:limit]
