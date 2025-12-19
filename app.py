"""
Lead Generation Agent - Streamlit Dashboard
Identify and rank business leads for 3D in-vitro models.
"""
import streamlit as st
import pandas as pd
import json
from pathlib import Path
import sys

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from config import DEMO_MODE, SCORING_WEIGHTS
from modules.scoring_engine import score_leads, ScoringEngine
from modules.linkedin_enricher import LinkedInEnricher
from modules.pubmed_search import PubMedSearcher
from modules.funding_checker import FundingChecker
from utils.helpers import filter_leads, get_score_color, format_location_split

# Page configuration
st.set_page_config(
    page_title="Lead Generation Agent | 3D In-Vitro Models",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for premium look
st.markdown("""
<style>
    /* Main styling */
    .main {
        background: linear-gradient(135deg, #0f0f1a 0%, #1a1a2e 100%);
    }
    
    /* Header styling */
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.5rem;
        font-weight: 800;
        margin-bottom: 0.5rem;
    }
    
    .sub-header {
        color: #a0aec0;
        font-size: 1.1rem;
        margin-bottom: 2rem;
    }
    
    /* Card styling */
    .metric-card {
        background: linear-gradient(145deg, #1e1e2e 0%, #2d2d44 100%);
        border-radius: 12px;
        padding: 1.5rem;
        border: 1px solid rgba(102, 126, 234, 0.2);
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.3);
    }
    
    .metric-value {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    .metric-label {
        color: #a0aec0;
        font-size: 0.9rem;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    /* Score badge styling */
    .score-hot {
        background: linear-gradient(90deg, #10B981 0%, #059669 100%);
        color: white;
        padding: 4px 12px;
        border-radius: 20px;
        font-weight: 600;
    }
    
    .score-high {
        background: linear-gradient(90deg, #3B82F6 0%, #2563EB 100%);
        color: white;
        padding: 4px 12px;
        border-radius: 20px;
        font-weight: 600;
    }
    
    .score-medium {
        background: linear-gradient(90deg, #F59E0B 0%, #D97706 100%);
        color: white;
        padding: 4px 12px;
        border-radius: 20px;
        font-weight: 600;
    }
    
    .score-low {
        background: linear-gradient(90deg, #EF4444 0%, #DC2626 100%);
        color: white;
        padding: 4px 12px;
        border-radius: 20px;
        font-weight: 600;
    }
    
    /* Table styling */
    .dataframe {
        background: #1e1e2e !important;
    }
    
    /* Status indicator */
    .status-demo {
        background: #F59E0B;
        color: #1a1a2e;
        padding: 4px 10px;
        border-radius: 4px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    
    .status-live {
        background: #10B981;
        color: white;
        padding: 4px 10px;
        border-radius: 4px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    
    /* Location split */
    .location-personal {
        color: #667eea;
    }
    
    .location-hq {
        color: #a0aec0;
    }
    
    .remote-badge {
        background: rgba(102, 126, 234, 0.2);
        color: #667eea;
        padding: 2px 8px;
        border-radius: 4px;
        font-size: 0.75rem;
        margin-left: 8px;
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background: #1a1a2e;
    }
    
    /* Button styling */
    .stButton > button {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 2rem;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
    }
    
    /* Progress bar */
    .score-bar {
        height: 8px;
        border-radius: 4px;
        background: #2d2d44;
        overflow: hidden;
    }
    
    .score-fill {
        height: 100%;
        border-radius: 4px;
        transition: width 0.5s ease;
    }
</style>
""", unsafe_allow_html=True)


def load_sample_data() -> list:
    """Load sample lead data from JSON file."""
    data_path = Path(__file__).parent / "data" / "sample_leads.json"
    
    if data_path.exists():
        with open(data_path, 'r') as f:
            return json.load(f)
    return []


def get_score_badge(score: int) -> str:
    """Generate HTML badge for score."""
    if score >= 80:
        return f'<span class="score-hot">🔥 {score}</span>'
    elif score >= 60:
        return f'<span class="score-high">⭐ {score}</span>'
    elif score >= 40:
        return f'<span class="score-medium">📊 {score}</span>'
    else:
        return f'<span class="score-low">❄️ {score}</span>'


def render_header():
    """Render the main header."""
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.markdown('<h1 class="main-header">🔬 Lead Generation Agent</h1>', unsafe_allow_html=True)
        st.markdown('<p class="sub-header">Identify and rank business leads for 3D in-vitro models</p>', unsafe_allow_html=True)
    
    with col2:
        if DEMO_MODE:
            st.markdown('<span class="status-demo">⚡ Demo Mode</span>', unsafe_allow_html=True)
            st.caption("Add API keys for live data")
        else:
            st.markdown('<span class="status-live">🟢 Live Mode</span>', unsafe_allow_html=True)


def render_sidebar():
    """Render the sidebar with filters."""
    with st.sidebar:
        st.markdown("## 🎯 Filters")
        
        # Keyword search
        keyword = st.text_input(
            "🔍 Search",
            placeholder="e.g., Oncology, Boston, Toxicology",
            help="Search by name, title, company, or skills"
        )
        
        # Score threshold
        min_score = st.slider(
            "📈 Minimum Score",
            min_value=0,
            max_value=100,
            value=0,
            step=5,
            help="Filter leads by minimum propensity score"
        )
        
        # Location filter
        location = st.selectbox(
            "📍 Location Hub",
            options=["All", "Boston", "San Francisco", "San Diego", "Basel", "Cambridge UK", "Other"],
            help="Filter by biotech hub location"
        )
        
        st.markdown("---")
        
        # Scoring weights info
        st.markdown("## 📊 Scoring Weights")
        
        for factor, weight in SCORING_WEIGHTS.items():
            label = factor.replace('_', ' ').title()
            st.progress(weight / 40, text=f"{label}: +{weight}")
        
        st.markdown("---")
        
        # Quick stats
        st.markdown("## 💡 Quick Tips")
        st.info("🔥 **Hot Leads** (80+): Director/VP roles at funded biotechs with DILI publications")
        st.info("⭐ **High Priority** (60+): Senior scientists using in-vitro models in biotech hubs")
    
    return keyword, min_score, location if location != "All" else None


def render_metrics(leads: list):
    """Render the metrics cards."""
    col1, col2, col3, col4 = st.columns(4)
    
    hot_leads = len([l for l in leads if l.get('score', 0) >= 80])
    high_priority = len([l for l in leads if 60 <= l.get('score', 0) < 80])
    avg_score = sum(l.get('score', 0) for l in leads) / len(leads) if leads else 0
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{len(leads)}</div>
            <div class="metric-label">Total Leads</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{hot_leads}</div>
            <div class="metric-label">🔥 Hot Leads</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{high_priority}</div>
            <div class="metric-label">⭐ High Priority</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{avg_score:.0f}</div>
            <div class="metric-label">Avg. Score</div>
        </div>
        """, unsafe_allow_html=True)


def render_lead_table(leads: list):
    """Render the main lead table."""
    if not leads:
        st.warning("No leads found matching your filters. Try adjusting the criteria.")
        return
    
    # Prepare DataFrame
    df_data = []
    for lead in leads:
        location_info = format_location_split(
            lead.get('location', ''),
            lead.get('hq_location', '')
        )
        
        df_data.append({
            'Rank': lead.get('rank', '-'),
            'Score': lead.get('score', 0),
            'Tier': lead.get('score_tier', ''),
            'Name': lead.get('name', ''),
            'Title': lead.get('title', ''),
            'Company': lead.get('company', ''),
            'Location': lead.get('location', ''),
            'HQ': lead.get('hq_location', ''),
            'Remote': '📍' if location_info['is_remote'] else '',
            'Email': lead.get('email', '')
        })
    
    df = pd.DataFrame(df_data)
    
    # Display with custom formatting
    st.markdown("### 📋 Lead Rankings")
    
    # Create styled dataframe
    def style_score(val):
        if val >= 80:
            return 'background-color: rgba(16, 185, 129, 0.3); color: #10B981; font-weight: bold;'
        elif val >= 60:
            return 'background-color: rgba(59, 130, 246, 0.3); color: #3B82F6; font-weight: bold;'
        elif val >= 40:
            return 'background-color: rgba(245, 158, 11, 0.3); color: #F59E0B; font-weight: bold;'
        else:
            return 'background-color: rgba(239, 68, 68, 0.3); color: #EF4444;'
    
    styled_df = df.style.applymap(style_score, subset=['Score'])
    
    st.dataframe(
        df,
        column_config={
            "Rank": st.column_config.NumberColumn("Rank", width="small"),
            "Score": st.column_config.ProgressColumn(
                "Score",
                min_value=0,
                max_value=100,
                format="%d",
            ),
            "Tier": st.column_config.TextColumn("Tier", width="medium"),
            "Name": st.column_config.TextColumn("Name", width="medium"),
            "Title": st.column_config.TextColumn("Title", width="large"),
            "Company": st.column_config.TextColumn("Company", width="medium"),
            "Location": st.column_config.TextColumn("📍 Location", width="medium"),
            "HQ": st.column_config.TextColumn("🏢 HQ", width="medium"),
            "Remote": st.column_config.TextColumn("", width="small"),
            "Email": st.column_config.TextColumn("Email", width="medium"),
        },
        hide_index=True,
        use_container_width=True
    )
    
    # Export button
    col1, col2, col3 = st.columns([1, 1, 2])
    with col1:
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button(
            "📥 Export to CSV",
            csv,
            "leads_export.csv",
            "text/csv",
            key='download-csv'
        )


def render_lead_details(leads: list):
    """Render expandable lead details."""
    st.markdown("### 🔍 Lead Details")
    
    for lead in leads[:5]:  # Show top 5 details
        with st.expander(f"{lead.get('score_tier', '')} {lead.get('name', 'Unknown')} - {lead.get('company', 'Unknown')}"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown(f"**Title:** {lead.get('title', 'N/A')}")
                st.markdown(f"**Company:** {lead.get('company', 'N/A')}")
                st.markdown(f"**Location:** {lead.get('location', 'N/A')}")
                st.markdown(f"**Company HQ:** {lead.get('hq_location', 'N/A')}")
                
                if lead.get('email'):
                    st.markdown(f"**Email:** {lead.get('email')}")
                if lead.get('phone'):
                    st.markdown(f"**Phone:** {lead.get('phone')}")
            
            with col2:
                st.markdown("**Score Breakdown:**")
                breakdown = lead.get('score_breakdown', {})
                
                for factor, value in breakdown.items():
                    max_val = SCORING_WEIGHTS.get(factor, 40)
                    label = factor.replace('_', ' ').title()
                    pct = value / max_val if max_val > 0 else 0
                    st.progress(pct, text=f"{label}: {value}/{max_val}")
                
                st.markdown("**Key Factors:**")
                for factor in lead.get('score_factors', []):
                    st.markdown(f"✓ {factor}")
            
            if lead.get('skills'):
                st.markdown("**Skills:** " + ", ".join(lead.get('skills', [])))
            
            if lead.get('linkedin_url'):
                st.link_button("🔗 View LinkedIn Profile", lead.get('linkedin_url'))


def enrich_linkedin_profile(linkedin_url: str) -> dict:
    """Fetch and enrich a LinkedIn profile using Proxycurl API."""
    enricher = LinkedInEnricher()
    pubmed = PubMedSearcher()
    funding = FundingChecker()
    
    # Get profile data
    profile = enricher.get_profile(linkedin_url)
    if not profile:
        return None
    
    # Get contact info
    contact = enricher.get_contact_info(linkedin_url)
    if contact:
        profile['email'] = contact.get('email', '')
        profile['phone'] = contact.get('phone', '')
    
    # Get company info for HQ location
    if profile.get('company_linkedin_url'):
        company_info = enricher.get_company_info(profile['company_linkedin_url'])
        if company_info:
            profile['hq_location'] = company_info.get('hq_location', '')
            profile['company_industry'] = company_info.get('industry', '')
    
    # Check funding status
    profile['has_series_ab_funding'] = funding.has_series_ab_funding(profile.get('company', ''))
    
    # Check PubMed for publications
    name = profile.get('name', '')
    if name:
        profile['dili_publication_last_2y'] = pubmed.has_dili_publications(name, years_back=2)
        profile['invitro_publication_last_2y'] = pubmed.has_invitro_publications(name, years_back=2)
    
    # Add the LinkedIn URL
    profile['linkedin_url'] = linkedin_url
    
    return profile


def render_linkedin_lookup():
    """Render LinkedIn URL lookup section."""
    st.markdown("### 🔗 Enrich LinkedIn Profile")
    
    if DEMO_MODE:
        st.warning("⚠️ **Demo Mode**: Add your Proxycurl API key to `.env` to enable live LinkedIn enrichment.")
        return None
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        linkedin_url = st.text_input(
            "Enter LinkedIn Profile URL",
            placeholder="https://linkedin.com/in/username",
            help="Paste a LinkedIn profile URL to fetch and score the lead"
        )
    
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        enrich_button = st.button("🔍 Enrich Profile", type="primary")
    
    if enrich_button and linkedin_url:
        if not linkedin_url.startswith('http'):
            linkedin_url = 'https://' + linkedin_url
        
        if 'linkedin.com' not in linkedin_url:
            st.error("Please enter a valid LinkedIn URL")
            return None
        
        with st.spinner("Fetching profile data from LinkedIn..."):
            profile = enrich_linkedin_profile(linkedin_url)
        
        if profile:
            # Score the profile
            scored = score_leads([profile])[0]
            
            # Display enriched profile card
            st.success(f"✅ Successfully enriched profile for **{scored.get('name', 'Unknown')}**")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-value">{scored.get('score', 0)}</div>
                    <div class="metric-label">{scored.get('score_tier', '')}</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"**Name:** {scored.get('name', 'N/A')}")
                st.markdown(f"**Title:** {scored.get('title', 'N/A')}")
                st.markdown(f"**Company:** {scored.get('company', 'N/A')}")
            
            with col3:
                st.markdown(f"**Location:** {scored.get('location', 'N/A')}")
                st.markdown(f"**HQ:** {scored.get('hq_location', 'N/A')}")
                if scored.get('email'):
                    st.markdown(f"**Email:** {scored.get('email')}")
            
            # Show score breakdown
            with st.expander("📊 Score Breakdown"):
                breakdown = scored.get('score_breakdown', {})
                for factor, value in breakdown.items():
                    max_val = SCORING_WEIGHTS.get(factor, 40)
                    label = factor.replace('_', ' ').title()
                    pct = value / max_val if max_val > 0 else 0
                    st.progress(pct, text=f"{label}: {value}/{max_val}")
                
                st.markdown("**Contributing Factors:**")
                for factor in scored.get('score_factors', []):
                    st.markdown(f"✓ {factor}")
            
            # Add to session state for display in main table
            if 'enriched_leads' not in st.session_state:
                st.session_state.enriched_leads = []
            
            # Check if already exists
            existing_urls = [l.get('linkedin_url') for l in st.session_state.enriched_leads]
            if linkedin_url not in existing_urls:
                st.session_state.enriched_leads.append(scored)
                st.info(f"Added to your leads list ({len(st.session_state.enriched_leads)} enriched leads)")
            
            return scored
        else:
            st.error("❌ Could not fetch profile. Please check the URL and try again.")
            st.caption("This could be due to: invalid URL, private profile, or API rate limiting")
    
    return None


def main():
    """Main application entry point."""
    # Render header
    render_header()
    
    # Render sidebar and get filters
    keyword, min_score, location = render_sidebar()
    
    # Load sample data
    raw_leads = load_sample_data()
    all_leads = raw_leads
    
    # Score all leads
    scored_leads = score_leads(all_leads)
    
    # Apply filters
    filtered_leads = filter_leads(
        scored_leads,
        keyword=keyword if keyword else None,
        min_score=min_score,
        location=location
    )
    
    # Render metrics
    st.markdown("<br>", unsafe_allow_html=True)
    render_metrics(filtered_leads)
    
    # Render table
    st.markdown("<br>", unsafe_allow_html=True)
    render_lead_table(filtered_leads)
    
    # Render details
    st.markdown("<br>", unsafe_allow_html=True)
    render_lead_details(filtered_leads)
    
    # Footer
    st.markdown("---")
    st.markdown(
        """
        <div style="text-align: center; color: #666;">
            <p>Lead Generation Agent for 3D In-Vitro Models | Built with Streamlit</p>
            <p style="font-size: 0.8rem;">
                Data sources: LinkedIn (Proxycurl), PubMed, Crunchbase | 
                Scoring based on Role Fit, Company Intent, Technographic, Location, and Scientific Intent
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()

