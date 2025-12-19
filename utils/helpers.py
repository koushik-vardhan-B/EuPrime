"""
Utility functions for the Lead Generation Agent.
"""
from typing import List, Dict, Any
import json


def format_location_split(personal_location: str, hq_location: str) -> Dict[str, str]:
    """
    Format personal and HQ locations for display.
    
    Args:
        personal_location: Lead's personal location
        hq_location: Company HQ location
        
    Returns:
        Dict with formatted locations and remote indicator
    """
    personal = personal_location.strip() if personal_location else "Unknown"
    hq = hq_location.strip() if hq_location else "Unknown"
    
    # Determine if remote
    is_remote = False
    if personal.lower() != hq.lower() and personal != "Unknown" and hq != "Unknown":
        # Check if they're in different regions
        personal_parts = set(personal.lower().replace(",", " ").split())
        hq_parts = set(hq.lower().replace(",", " ").split())
        
        # If no overlap in location parts, likely remote
        if not personal_parts.intersection(hq_parts):
            is_remote = True
    
    return {
        "personal": personal,
        "hq": hq,
        "is_remote": is_remote,
        "display": f"{personal} {'📍 (Remote from HQ)' if is_remote else ''}"
    }


def clean_linkedin_url(url: str) -> str:
    """
    Clean and normalize LinkedIn URL.
    
    Args:
        url: LinkedIn profile URL
        
    Returns:
        Normalized URL
    """
    if not url:
        return ""
    
    url = url.strip().lower()
    
    # Ensure https://
    if not url.startswith('http'):
        url = 'https://' + url
    
    # Normalize linkedin.com domain
    url = url.replace('http://', 'https://')
    url = url.replace('www.linkedin.com', 'linkedin.com')
    
    # Remove trailing slashes
    url = url.rstrip('/')
    
    return url


def parse_name(full_name: str) -> Dict[str, str]:
    """
    Parse full name into first and last name.
    
    Args:
        full_name: Full name string
        
    Returns:
        Dict with first_name and last_name
    """
    if not full_name:
        return {"first_name": "", "last_name": ""}
    
    parts = full_name.strip().split()
    
    if len(parts) == 1:
        return {"first_name": parts[0], "last_name": ""}
    elif len(parts) == 2:
        return {"first_name": parts[0], "last_name": parts[1]}
    else:
        # Assume last part is last name, rest is first name
        return {"first_name": " ".join(parts[:-1]), "last_name": parts[-1]}


def export_to_csv(leads: List[Dict[str, Any]], filepath: str) -> None:
    """
    Export leads to CSV file.
    
    Args:
        leads: List of lead dictionaries
        filepath: Output file path
    """
    import csv
    
    if not leads:
        return
    
    # Define columns
    columns = [
        'rank', 'score', 'score_tier', 'name', 'title', 'company',
        'location', 'hq_location', 'email', 'phone', 'linkedin_url'
    ]
    
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=columns, extrasaction='ignore')
        writer.writeheader()
        
        for lead in leads:
            row = {col: lead.get(col, '') for col in columns}
            writer.writerow(row)


def filter_leads(leads: List[Dict[str, Any]], 
                 keyword: str = None,
                 min_score: int = None,
                 location: str = None) -> List[Dict[str, Any]]:
    """
    Filter leads by various criteria.
    
    Args:
        leads: List of lead dictionaries
        keyword: Keyword to search in name, title, company
        min_score: Minimum score threshold
        location: Location filter
        
    Returns:
        Filtered list of leads
    """
    filtered = leads
    
    if keyword:
        keyword = keyword.lower()
        filtered = [
            lead for lead in filtered
            if keyword in lead.get('name', '').lower()
            or keyword in lead.get('title', '').lower()
            or keyword in lead.get('company', '').lower()
            or keyword in ' '.join(lead.get('skills', [])).lower()
        ]
    
    if min_score is not None:
        filtered = [lead for lead in filtered if lead.get('score', 0) >= min_score]
    
    if location:
        location = location.lower()
        filtered = [
            lead for lead in filtered
            if location in lead.get('location', '').lower()
            or location in lead.get('hq_location', '').lower()
        ]
    
    return filtered


def get_score_color(score: int) -> str:
    """
    Get color for score display.
    
    Args:
        score: Score value (0-100)
        
    Returns:
        Hex color code
    """
    if score >= 80:
        return "#10B981"  # Green
    elif score >= 60:
        return "#3B82F6"  # Blue
    elif score >= 40:
        return "#F59E0B"  # Orange
    elif score >= 20:
        return "#EF4444"  # Red
    else:
        return "#6B7280"  # Gray
