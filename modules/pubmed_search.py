"""
PubMed Search Module for Scientific Publications
Uses NCBI E-utilities API
"""
import requests
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import xml.etree.ElementTree as ET
import sys
sys.path.append('..')
from config import NCBI_API_KEY, SCIENTIFIC_KEYWORDS


class PubMedSearcher:
    """Search PubMed for scientific publications related to leads."""
    
    BASE_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or NCBI_API_KEY
    
    def search_author_publications(self, author_name: str, 
                                   keywords: List[str] = None,
                                   years_back: int = 2) -> List[Dict[str, Any]]:
        """
        Search for publications by an author with optional keyword filter.
        
        Args:
            author_name: Full name of the author
            keywords: List of keywords to filter publications
            years_back: How many years back to search
            
        Returns:
            List of publication dicts
        """
        keywords = keywords or SCIENTIFIC_KEYWORDS
        
        # Build search query
        # Format: "author_name"[Author] AND (keyword1 OR keyword2)
        author_query = f'"{author_name}"[Author]'
        keyword_query = " OR ".join([f'"{kw}"' for kw in keywords])
        
        # Add date filter
        end_date = datetime.now()
        start_date = end_date - timedelta(days=years_back * 365)
        date_filter = f'{start_date.strftime("%Y/%m/%d")}:{end_date.strftime("%Y/%m/%d")}[PDAT]'
        
        full_query = f'{author_query} AND ({keyword_query}) AND {date_filter}'
        
        # Search PubMed
        article_ids = self._search(full_query)
        
        if not article_ids:
            return []
        
        # Fetch article details
        return self._fetch_articles(article_ids)
    
    def has_dili_publications(self, author_name: str, years_back: int = 2) -> bool:
        """
        Check if author has DILI-related publications in the last N years.
        
        Args:
            author_name: Full name of the author
            years_back: How many years back to check
            
        Returns:
            True if author has relevant publications
        """
        dili_keywords = [
            "drug-induced liver injury", "DILI",
            "hepatotoxicity", "liver toxicity",
            "drug hepatotoxicity"
        ]
        
        publications = self.search_author_publications(
            author_name, 
            keywords=dili_keywords,
            years_back=years_back
        )
        
        return len(publications) > 0
    
    def has_invitro_publications(self, author_name: str, years_back: int = 2) -> bool:
        """
        Check if author has in-vitro/3D model publications.
        
        Args:
            author_name: Full name of the author
            years_back: How many years back to check
            
        Returns:
            True if author has relevant publications
        """
        invitro_keywords = [
            "in vitro", "in-vitro",
            "3D cell culture", "organoid",
            "organ-on-chip", "microphysiological",
            "spheroid", "3D model"
        ]
        
        publications = self.search_author_publications(
            author_name,
            keywords=invitro_keywords,
            years_back=years_back
        )
        
        return len(publications) > 0
    
    def search_topic(self, topic: str, limit: int = 20) -> List[Dict[str, Any]]:
        """
        Search for publications on a specific topic (to find potential leads).
        
        Args:
            topic: Search topic
            limit: Max number of results
            
        Returns:
            List of publication dicts with author info
        """
        # Add date filter for last 2 years
        end_date = datetime.now()
        start_date = end_date - timedelta(days=2 * 365)
        date_filter = f'{start_date.strftime("%Y/%m/%d")}:{end_date.strftime("%Y/%m/%d")}[PDAT]'
        
        query = f'({topic}) AND {date_filter}'
        
        article_ids = self._search(query, limit=limit)
        
        if not article_ids:
            return []
        
        return self._fetch_articles(article_ids)
    
    def _search(self, query: str, limit: int = 50) -> List[str]:
        """Execute search query and return article IDs."""
        params = {
            "db": "pubmed",
            "term": query,
            "retmax": limit,
            "retmode": "json",
            "sort": "relevance"
        }
        
        if self.api_key:
            params["api_key"] = self.api_key
        
        try:
            response = requests.get(
                f"{self.BASE_URL}/esearch.fcgi",
                params=params,
                timeout=15
            )
            response.raise_for_status()
            data = response.json()
            return data.get("esearchresult", {}).get("idlist", [])
        except requests.RequestException as e:
            print(f"PubMed search error: {e}")
            return []
    
    def _fetch_articles(self, article_ids: List[str]) -> List[Dict[str, Any]]:
        """Fetch article details for given IDs."""
        if not article_ids:
            return []
        
        params = {
            "db": "pubmed",
            "id": ",".join(article_ids),
            "retmode": "xml"
        }
        
        if self.api_key:
            params["api_key"] = self.api_key
        
        try:
            response = requests.get(
                f"{self.BASE_URL}/efetch.fcgi",
                params=params,
                timeout=30
            )
            response.raise_for_status()
            return self._parse_articles_xml(response.text)
        except requests.RequestException as e:
            print(f"PubMed fetch error: {e}")
            return []
    
    def _parse_articles_xml(self, xml_text: str) -> List[Dict[str, Any]]:
        """Parse PubMed XML response into article dicts."""
        articles = []
        
        try:
            root = ET.fromstring(xml_text)
            
            for article in root.findall(".//PubmedArticle"):
                medline = article.find(".//MedlineCitation")
                if medline is None:
                    continue
                
                article_data = article.find(".//Article")
                if article_data is None:
                    continue
                
                # Get PMID
                pmid_elem = medline.find("PMID")
                pmid = pmid_elem.text if pmid_elem is not None else ""
                
                # Get title
                title_elem = article_data.find("ArticleTitle")
                title = title_elem.text if title_elem is not None else ""
                
                # Get publication date
                pub_date = self._extract_pub_date(article_data)
                
                # Get authors
                authors = self._extract_authors(article_data)
                
                # Get journal
                journal_elem = article_data.find(".//Journal/Title")
                journal = journal_elem.text if journal_elem is not None else ""
                
                articles.append({
                    "pmid": pmid,
                    "title": title,
                    "authors": authors,
                    "journal": journal,
                    "pub_date": pub_date,
                    "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
                })
        except ET.ParseError as e:
            print(f"XML parse error: {e}")
        
        return articles
    
    def _extract_pub_date(self, article: ET.Element) -> str:
        """Extract publication date from article element."""
        date_elem = article.find(".//PubDate")
        if date_elem is None:
            return ""
        
        year = date_elem.find("Year")
        month = date_elem.find("Month")
        
        year_str = year.text if year is not None else ""
        month_str = month.text if month is not None else ""
        
        return f"{month_str} {year_str}".strip()
    
    def _extract_authors(self, article: ET.Element) -> List[Dict[str, str]]:
        """Extract author names from article element."""
        authors = []
        
        for author in article.findall(".//Author"):
            lastname = author.find("LastName")
            forename = author.find("ForeName")
            affiliation = author.find(".//Affiliation")
            
            if lastname is not None:
                authors.append({
                    "name": f"{forename.text if forename is not None else ''} {lastname.text}".strip(),
                    "affiliation": affiliation.text if affiliation is not None else ""
                })
        
        return authors


def get_demo_publications() -> List[Dict[str, Any]]:
    """Return demo publications for testing."""
    return [
        {
            "pmid": "12345678",
            "title": "Three-dimensional hepatocyte cultures for DILI prediction",
            "authors": [
                {"name": "Sarah Mitchell", "affiliation": "Vertex Pharmaceuticals"},
                {"name": "James Chen", "affiliation": "MIT"}
            ],
            "journal": "Toxicological Sciences",
            "pub_date": "Jan 2024",
            "url": "https://pubmed.ncbi.nlm.nih.gov/12345678/"
        },
        {
            "pmid": "87654321",
            "title": "Organ-on-chip models for preclinical drug safety assessment",
            "authors": [
                {"name": "Maria Garcia", "affiliation": "Roche"},
                {"name": "Robert Kim", "affiliation": "Stanford"}
            ],
            "journal": "Drug Discovery Today",
            "pub_date": "Mar 2024",
            "url": "https://pubmed.ncbi.nlm.nih.gov/87654321/"
        }
    ]
