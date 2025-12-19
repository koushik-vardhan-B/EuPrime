"""
Propensity to Buy Scoring Engine
Calculates lead scores based on weighted factors.
"""
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
import sys
sys.path.append('..')
from config import (
    SCORING_WEIGHTS, 
    ROLE_KEYWORDS, 
    TECH_KEYWORDS, 
    LOCATION_HUBS,
    SCIENTIFIC_KEYWORDS
)


@dataclass
class ScoreBreakdown:
    """Detailed breakdown of a lead's score."""
    role_fit: int = 0
    company_intent: int = 0
    technographic: int = 0
    location: int = 0
    scientific_intent: int = 0
    total_raw: int = 0
    total_normalized: int = 0
    factors: List[str] = field(default_factory=list)


class ScoringEngine:
    """
    Calculate Propensity to Buy scores for leads.
    
    Scoring Factors:
    - Role Fit (+30): Title contains Toxicology, Safety, or 3D
    - Company Intent (+20): Recent Series A/B funding
    - Technographic (+25): Uses in-vitro models or NAMs
    - Location (+10): Located in biotech hubs
    - Scientific Intent (+40): Published DILI paper in last 2 years
    
    Max raw score: 125, normalized to 0-100
    """
    
    def __init__(self, weights: Dict[str, int] = None):
        self.weights = weights or SCORING_WEIGHTS
        self.max_score = sum(self.weights.values())
    
    def calculate_score(self, lead: Dict[str, Any]) -> ScoreBreakdown:
        """
        Calculate propensity score for a lead.
        
        Args:
            lead: Dict containing lead data with keys:
                - title: Job title
                - company: Company name
                - location: Personal location
                - hq_location: Company HQ location
                - has_series_ab_funding: Boolean for funding status
                - uses_invitro: Boolean for in-vitro usage
                - tech_stack: Description of technology used
                - dili_publication_last_2y: Boolean for DILI publications
                - invitro_publication_last_2y: Boolean for in-vitro publications
                
        Returns:
            ScoreBreakdown with detailed scoring
        """
        breakdown = ScoreBreakdown()
        
        # Role Fit Score
        breakdown.role_fit = self._score_role_fit(lead)
        if breakdown.role_fit > 0:
            breakdown.factors.append(f"Role fit: {lead.get('title', 'Unknown')}")
        
        # Company Intent Score
        breakdown.company_intent = self._score_company_intent(lead)
        if breakdown.company_intent > 0:
            breakdown.factors.append(f"Funded company: {lead.get('company', 'Unknown')}")
        
        # Technographic Score
        breakdown.technographic = self._score_technographic(lead)
        if breakdown.technographic > 0:
            breakdown.factors.append("Uses in-vitro/NAM technology")
        
        # Location Score
        breakdown.location = self._score_location(lead)
        if breakdown.location > 0:
            loc = lead.get('hq_location') or lead.get('location', 'Unknown')
            breakdown.factors.append(f"Biotech hub: {loc}")
        
        # Scientific Intent Score
        breakdown.scientific_intent = self._score_scientific_intent(lead)
        if breakdown.scientific_intent > 0:
            breakdown.factors.append("Published DILI/toxicity research")
        
        # Calculate totals
        breakdown.total_raw = (
            breakdown.role_fit +
            breakdown.company_intent +
            breakdown.technographic +
            breakdown.location +
            breakdown.scientific_intent
        )
        
        # Normalize to 0-100
        breakdown.total_normalized = self._normalize_score(breakdown.total_raw)
        
        return breakdown
    
    def _score_role_fit(self, lead: Dict[str, Any]) -> int:
        """Score based on job title relevance."""
        title = lead.get('title', '').lower()
        
        if not title:
            return 0
        
        # Check for matching keywords
        for keyword in ROLE_KEYWORDS:
            if keyword in title:
                return self.weights['role_fit']
        
        # Partial score for senior roles in related fields
        senior_keywords = ['director', 'head', 'vp', 'vice president', 'chief']
        science_keywords = ['research', 'science', 'biology', 'chemistry', 'pharmacology']
        
        is_senior = any(kw in title for kw in senior_keywords)
        is_science = any(kw in title for kw in science_keywords)
        
        if is_senior and is_science:
            return self.weights['role_fit'] // 2  # Half points
        
        return 0
    
    def _score_company_intent(self, lead: Dict[str, Any]) -> int:
        """Score based on company funding status."""
        if lead.get('has_series_ab_funding'):
            return self.weights['company_intent']
        return 0
    
    def _score_technographic(self, lead: Dict[str, Any]) -> int:
        """Score based on technology usage."""
        # Direct flag
        if lead.get('uses_invitro'):
            return self.weights['technographic']
        
        # Check tech stack description
        tech_stack = lead.get('tech_stack', '').lower()
        summary = lead.get('summary', '').lower()
        skills = ' '.join(lead.get('skills', [])).lower()
        
        combined_text = f"{tech_stack} {summary} {skills}"
        
        for keyword in TECH_KEYWORDS:
            if keyword in combined_text:
                return self.weights['technographic']
        
        # Check for in-vitro publications
        if lead.get('invitro_publication_last_2y'):
            return self.weights['technographic']
        
        return 0
    
    def _score_location(self, lead: Dict[str, Any]) -> int:
        """Score based on location in biotech hubs."""
        # Check both personal and HQ location
        locations = [
            lead.get('location', '').lower(),
            lead.get('hq_location', '').lower()
        ]
        
        for location in locations:
            if not location:
                continue
            for hub in LOCATION_HUBS:
                if hub in location:
                    return self.weights['location']
        
        return 0
    
    def _score_scientific_intent(self, lead: Dict[str, Any]) -> int:
        """Score based on DILI publication history."""
        if lead.get('dili_publication_last_2y'):
            return self.weights['scientific_intent']
        
        # Check publications list if available
        publications = lead.get('publications', [])
        for pub in publications:
            title = pub.get('title', '').lower()
            for keyword in SCIENTIFIC_KEYWORDS:
                if keyword in title:
                    return self.weights['scientific_intent']
        
        return 0
    
    def _normalize_score(self, raw_score: int) -> int:
        """Normalize raw score to 0-100 scale."""
        if self.max_score == 0:
            return 0
        normalized = int((raw_score / self.max_score) * 100)
        return min(100, max(0, normalized))
    
    def get_score_tier(self, score: int) -> str:
        """
        Get tier label based on score.
        
        Args:
            score: Normalized score (0-100)
            
        Returns:
            Tier label string
        """
        if score >= 80:
            return "🔥 Hot Lead"
        elif score >= 60:
            return "⭐ High Priority"
        elif score >= 40:
            return "📊 Medium Priority"
        elif score >= 20:
            return "📋 Low Priority"
        else:
            return "❄️ Cold Lead"
    
    def explain_score(self, breakdown: ScoreBreakdown) -> str:
        """
        Generate human-readable explanation of score.
        
        Args:
            breakdown: ScoreBreakdown object
            
        Returns:
            Explanation string
        """
        lines = [
            f"**Score: {breakdown.total_normalized}/100** ({self.get_score_tier(breakdown.total_normalized)})",
            "",
            "**Contributing Factors:**"
        ]
        
        if breakdown.factors:
            for factor in breakdown.factors:
                lines.append(f"  ✓ {factor}")
        else:
            lines.append("  ✗ No matching factors")
        
        lines.extend([
            "",
            "**Score Breakdown:**",
            f"  • Role Fit: {breakdown.role_fit}/{self.weights['role_fit']}",
            f"  • Company Intent: {breakdown.company_intent}/{self.weights['company_intent']}",
            f"  • Technographic: {breakdown.technographic}/{self.weights['technographic']}",
            f"  • Location: {breakdown.location}/{self.weights['location']}",
            f"  • Scientific Intent: {breakdown.scientific_intent}/{self.weights['scientific_intent']}",
        ])
        
        return "\n".join(lines)


def score_leads(leads: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Score and rank a list of leads.
    
    Args:
        leads: List of lead dictionaries
        
    Returns:
        List of leads sorted by score (descending) with score data added
    """
    engine = ScoringEngine()
    scored_leads = []
    
    for lead in leads:
        breakdown = engine.calculate_score(lead)
        scored_lead = {
            **lead,
            'score': breakdown.total_normalized,
            'score_tier': engine.get_score_tier(breakdown.total_normalized),
            'score_breakdown': {
                'role_fit': breakdown.role_fit,
                'company_intent': breakdown.company_intent,
                'technographic': breakdown.technographic,
                'location': breakdown.location,
                'scientific_intent': breakdown.scientific_intent,
            },
            'score_factors': breakdown.factors
        }
        scored_leads.append(scored_lead)
    
    # Sort by score descending
    scored_leads.sort(key=lambda x: x['score'], reverse=True)
    
    # Add rank
    for i, lead in enumerate(scored_leads, 1):
        lead['rank'] = i
    
    return scored_leads
