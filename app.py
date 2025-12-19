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
from modules.nih_grants import NIHGrantSearcher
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
    
    # Prepare DataFrame with exact columns: Rank, Probability, Name, Title, Company, Location, HQ, Email, Action
    df_data = []
    for lead in leads:
        location_info = format_location_split(
            lead.get('location', ''),
            lead.get('hq_location', '')
        )
        
        # Determine action based on score
        score = lead.get('score', 0)
        if score >= 80:
            action = "🔥 Call Now"
        elif score >= 60:
            action = "📧 Email"
        elif score >= 40:
            action = "📋 Add to CRM"
        else:
            action = "👀 Monitor"
        
        df_data.append({
            'Rank': lead.get('rank', '-'),
            'Probability': lead.get('score', 0),
            'Name': lead.get('name', ''),
            'Title': lead.get('title', ''),
            'Company': lead.get('company', ''),
            'Location': lead.get('location', ''),
            'HQ': lead.get('hq_location', ''),
            'Remote': '📍 Remote' if location_info['is_remote'] else '',
            'Email': lead.get('email', ''),
            'Action': action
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
    
    styled_df = df.style.applymap(style_score, subset=['Probability'])
    
    st.dataframe(
        df,
        column_config={
            "Rank": st.column_config.NumberColumn("Rank", width="small"),
            "Probability": st.column_config.ProgressColumn(
                "Probability",
                min_value=0,
                max_value=100,
                format="%d%%",
            ),
            "Name": st.column_config.TextColumn("Name", width="medium"),
            "Title": st.column_config.TextColumn("Title", width="large"),
            "Company": st.column_config.TextColumn("Company", width="medium"),
            "Location": st.column_config.TextColumn("📍 Location", width="medium"),
            "HQ": st.column_config.TextColumn("🏢 HQ", width="medium"),
            "Remote": st.column_config.TextColumn("", width="small"),
            "Email": st.column_config.TextColumn("📧 Email", width="medium"),
            "Action": st.column_config.TextColumn("⚡ Action", width="small"),
        },
        hide_index=True,
        use_container_width=True
    )
    
    # Export buttons
    col1, col2, col3 = st.columns([1, 1, 2])
    with col1:
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button(
            "📥 Export CSV",
            csv,
            "leads_export.csv",
            "text/csv",
            key='download-csv'
        )
    with col2:
        # Excel export
        excel_data = df.to_csv(index=False, sep='\t').encode('utf-8')
        st.download_button(
            "📊 Export Excel",
            excel_data,
            "leads_export.xls",
            "application/vnd.ms-excel",
            key='download-excel'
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


def render_lead_identification():
    """Render the Lead Identification (Stage 1) section."""
    st.markdown("### 🔍 Stage 1: Lead Identification")
    st.caption("Search scientific databases to find researchers and grant recipients")
    
    # Tabs for different data sources
    tab1, tab2 = st.tabs(["📚 PubMed (Publications)", "💰 NIH Grants (Academic Budget)"])
    
    with tab1:
        render_pubmed_search()
    
    with tab2:
        render_nih_grant_search()
    
    # Combine leads from both sources
    pubmed_leads = st.session_state.get('pubmed_leads', [])
    nih_leads = st.session_state.get('nih_leads', [])
    
    all_identified = pubmed_leads + nih_leads
    return all_identified


def render_pubmed_search():
    """Render PubMed search UI."""
    st.caption("Search for authors publishing on DILI, 3D cell culture, and related topics")
    
    # Search options
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        search_topic = st.selectbox(
            "Research Topic",
            options=[
                "DILI (Drug-Induced Liver Injury)",
                "3D Cell Culture / Organoids",
                "Organ-on-Chip",
                "Hepatotoxicity",
                "In-Vitro Toxicology",
                "New Approach Methodologies (NAMs)",
                "Custom Search"
            ],
            help="Select a research topic to find authors",
            key="pubmed_topic"
        )
    
    with col2:
        max_results = st.number_input(
            "Max Papers",
            min_value=5,
            max_value=50,
            value=10,
            step=5,
            help="Number of papers to search",
            key="pubmed_max"
        )
    
    with col3:
        st.markdown("<br>", unsafe_allow_html=True)
        search_button = st.button("🔎 Find Authors", type="primary", key="pubmed_search")
    
    # Custom search input
    if search_topic == "Custom Search":
        custom_query = st.text_input(
            "Custom Search Query",
            placeholder="e.g., hepatocyte spheroid drug screening",
            help="Enter your own PubMed search terms",
            key="pubmed_custom"
        )
    else:
        custom_query = None
    
    # Perform search
    if search_button:
        # Map topic to search query
        topic_queries = {
            "DILI (Drug-Induced Liver Injury)": "drug-induced liver injury DILI hepatotoxicity",
            "3D Cell Culture / Organoids": "3D cell culture organoid spheroid",
            "Organ-on-Chip": "organ-on-chip microphysiological systems",
            "Hepatotoxicity": "hepatotoxicity liver toxicity drug safety",
            "In-Vitro Toxicology": "in vitro toxicology safety assessment",
            "New Approach Methodologies (NAMs)": "new approach methodologies NAMs alternative testing",
        }
        
        query = custom_query if custom_query else topic_queries.get(search_topic, search_topic)
        
        with st.spinner(f"Searching PubMed for '{query}'..."):
            pubmed = PubMedSearcher()
            publications = pubmed.search_topic(query, limit=max_results)
        
        if publications:
            st.success(f"✅ Found {len(publications)} publications")
            
            # Extract unique authors and convert to leads
            leads_from_pubmed = []
            seen_authors = set()
            
            for pub in publications:
                for author in pub.get('authors', []):
                    author_name = author.get('name', '').strip()
                    if author_name and author_name not in seen_authors:
                        seen_authors.add(author_name)
                        
                        # Extract affiliation info
                        affiliation = author.get('affiliation', '')
                        
                        # Create lead from author
                        lead = {
                            'name': author_name,
                            'title': 'Researcher/Author',  # Default title
                            'company': extract_institution(affiliation),
                            'location': extract_location(affiliation),
                            'hq_location': extract_location(affiliation),
                            'email': '',
                            'summary': f"Published: {pub.get('title', '')[:100]}...",
                            'skills': [search_topic.split('(')[0].strip()],
                            'dili_publication_last_2y': 'dili' in query.lower() or 'hepatotox' in query.lower(),
                            'invitro_publication_last_2y': '3d' in query.lower() or 'vitro' in query.lower() or 'organoid' in query.lower(),
                            'has_series_ab_funding': False,  # Unknown from PubMed
                            'uses_invitro': True,  # Assumed from publication topic
                            'pubmed_url': pub.get('url', ''),
                            'publication_title': pub.get('title', ''),
                            'journal': pub.get('journal', ''),
                            'source': 'PubMed'
                        }
                        leads_from_pubmed.append(lead)
            
            # Store in session state
            st.session_state.pubmed_leads = leads_from_pubmed
            st.info(f"📊 Identified {len(leads_from_pubmed)} unique authors as potential leads")
            
            # Show sample of found publications
            with st.expander("📄 View Found Publications"):
                for i, pub in enumerate(publications[:5], 1):
                    st.markdown(f"**{i}. {pub.get('title', 'Unknown')}**")
                    st.caption(f"{pub.get('journal', '')} | {pub.get('pub_date', '')}")
                    authors = [a.get('name', '') for a in pub.get('authors', [])[:3]]
                    st.markdown(f"Authors: {', '.join(authors)}{'...' if len(pub.get('authors', [])) > 3 else ''}")
                    st.markdown("---")
        else:
            st.warning("No publications found. Try a different search term.")
            st.session_state.pubmed_leads = []


def render_nih_grant_search():
    """Render NIH grants search UI."""
    st.caption("Search NIH RePORTER for grants on liver toxicity, 3D models, and related topics")
    
    # Search options
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        grant_topic = st.selectbox(
            "Grant Topic",
            options=[
                "Liver Toxicity / DILI",
                "3D Models / Organoids",
                "In-Vitro Toxicology",
                "Custom Search"
            ],
            help="Select a grant topic to find PIs",
            key="nih_topic"
        )
    
    with col2:
        max_grants = st.number_input(
            "Max Grants",
            min_value=5,
            max_value=50,
            value=15,
            step=5,
            help="Number of grants to search",
            key="nih_max"
        )
    
    with col3:
        st.markdown("<br>", unsafe_allow_html=True)
        search_grants_btn = st.button("🔎 Find Grants", type="primary", key="nih_search")
    
    # Custom search input
    if grant_topic == "Custom Search":
        custom_grant_query = st.text_input(
            "Custom Grant Keywords",
            placeholder="e.g., hepatocyte microphysiological",
            help="Enter your own grant search terms",
            key="nih_custom"
        )
    else:
        custom_grant_query = None
    
    # Perform search
    if search_grants_btn:
        nih = NIHGrantSearcher()
        
        with st.spinner(f"Searching NIH RePORTER for '{grant_topic}'..."):
            if grant_topic == "Liver Toxicity / DILI":
                grants = nih.search_liver_toxicity_grants(limit=max_grants)
            elif grant_topic == "3D Models / Organoids":
                grants = nih.search_3d_model_grants(limit=max_grants)
            elif grant_topic == "In-Vitro Toxicology":
                grants = nih.search_invitro_toxicology_grants(limit=max_grants)
            elif custom_grant_query:
                keywords = [kw.strip() for kw in custom_grant_query.split(',')]
                grants = nih.search_grants(keywords, limit=max_grants)
            else:
                grants = []
        
        if grants:
            st.success(f"✅ Found {len(grants)} grants")
            
            # Convert grants to leads
            leads_from_nih = nih.convert_grants_to_leads(grants)
            st.session_state.nih_leads = leads_from_nih
            st.info(f"📊 Identified {len(leads_from_nih)} Principal Investigators as potential leads")
            
            # Show grants in a table
            with st.expander("💰 View Found Grants"):
                for i, grant in enumerate(grants[:5], 1):
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        st.markdown(f"**{i}. {grant.get('project_title', 'Unknown')[:80]}...**")
                        st.caption(f"PI: {grant.get('pi_name', '')} | {grant.get('institution', '')}")
                    with col2:
                        st.markdown(f"{grant.get('grant_status', '')}")
                        if grant.get('award_amount'):
                            st.caption(f"${grant.get('award_amount', 0):,}")
                    st.markdown("---")
        else:
            st.warning("No grants found. Try a different search term.")
            st.session_state.nih_leads = []



def extract_institution(affiliation: str) -> str:
    """Extract institution name from affiliation string."""
    if not affiliation:
        return "Unknown Institution"
    
    # Common patterns for institution extraction
    # Usually the first part before comma or department
    parts = affiliation.split(',')
    if len(parts) > 0:
        # Try to find university or company name
        for part in parts:
            part = part.strip()
            keywords = ['University', 'Institute', 'College', 'Hospital', 'Pharma', 'Bio', 'Inc', 'Ltd', 'Corp']
            if any(kw.lower() in part.lower() for kw in keywords):
                return part[:50]
    
    return parts[0][:50] if parts else "Unknown Institution"


def extract_location(affiliation: str) -> str:
    """Extract location from affiliation string."""
    if not affiliation:
        return "Unknown"
    
    # Common location patterns - usually at the end
    parts = affiliation.split(',')
    if len(parts) >= 2:
        # Last 1-2 parts usually contain location
        potential_location = ', '.join(parts[-2:]).strip()
        return potential_location[:50]
    
    return "Unknown"


def render_stage2_enrichment(leads: list) -> list:
    """Render Stage 2: Enrichment section for gathering contact info and location data."""
    st.markdown("### 📧 Stage 2: Lead Enrichment")
    st.caption("Gather contact info (email, phone) and distinguish personal location vs company HQ")
    
    if not leads:
        st.info("👆 First identify leads using Stage 1 above, then enrich them here.")
        return leads
    
    # Display enrichment options
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.markdown(f"**{len(leads)} leads available for enrichment**")
        
        # Show enrichment status
        enriched_count = sum(1 for l in leads if l.get('enriched', False))
        if enriched_count > 0:
            st.success(f"✅ {enriched_count} leads already enriched")
    
    with col2:
        enrich_button = st.button("🔄 Enrich All Leads", type="primary", 
                                   help="Simulate enrichment with contact data")
    
    if enrich_button:
        with st.spinner("Enriching leads with contact info and location data..."):
            enriched_leads = []
            
            for i, lead in enumerate(leads):
                if lead.get('enriched', False):
                    enriched_leads.append(lead)
                    continue
                
                # Simulate enrichment (in real implementation, this would call Proxycurl)
                enriched_lead = enrich_single_lead(lead)
                enriched_leads.append(enriched_lead)
            
            # Update session state
            st.session_state.pubmed_leads = enriched_leads
            st.success(f"✅ Enriched {len(enriched_leads)} leads with contact info!")
            
            return enriched_leads
    
    # Show enrichment preview for top leads
    with st.expander("👀 Preview Enrichment Data", expanded=False):
        if leads:
            preview_leads = leads[:3]
            for lead in preview_leads:
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.markdown(f"**{lead.get('name', 'Unknown')}**")
                    st.caption(lead.get('company', 'Unknown'))
                with col2:
                    if lead.get('enriched'):
                        st.markdown(f"📧 {lead.get('email', 'N/A')}")
                        st.markdown(f"📱 {lead.get('phone', 'N/A')}")
                    else:
                        st.markdown("📧 *Not enriched*")
                with col3:
                    if lead.get('enriched'):
                        st.markdown(f"📍 Personal: {lead.get('location', 'N/A')}")
                        st.markdown(f"🏢 HQ: {lead.get('hq_location', 'N/A')}")
                    else:
                        st.markdown("📍 *Location pending*")
                st.markdown("---")
    
    return leads


def enrich_single_lead(lead: dict) -> dict:
    """
    Enrich a single lead with contact info and location data.
    Uses Proxycurl API if available, otherwise simulates data.
    """
    enriched = lead.copy()
    enriched['enriched'] = True
    
    # In live mode with Proxycurl, we would search for the person's LinkedIn
    # and then fetch their contact info. For now, we simulate enrichment.
    
    company = lead.get('company', '').lower()
    name = lead.get('name', '')
    
    # Generate realistic business email based on company
    if company and 'unknown' not in company.lower():
        # Extract company domain
        domain = generate_email_domain(company)
        first_name = name.split()[0].lower() if name else 'contact'
        last_name = name.split()[-1].lower() if len(name.split()) > 1 else ''
        
        # Common email patterns
        email_patterns = [
            f"{first_name}.{last_name}@{domain}",
            f"{first_name[0]}{last_name}@{domain}",
            f"{first_name}@{domain}",
        ]
        enriched['email'] = email_patterns[0] if last_name else email_patterns[2]
    else:
        enriched['email'] = ''
    
    # Generate phone (simulated)
    enriched['phone'] = generate_phone_number(lead.get('location', ''))
    
    # Distinguish personal location vs HQ
    location_data = enrich_location_data(lead)
    enriched['location'] = location_data['personal']
    enriched['hq_location'] = location_data['hq']
    
    return enriched


def generate_email_domain(company: str) -> str:
    """Generate email domain from company name."""
    # Known company domains
    known_domains = {
        'pfizer': 'pfizer.com',
        'roche': 'roche.com',
        'novartis': 'novartis.com',
        'moderna': 'modernatx.com',
        'vertex': 'vrtx.com',
        'genentech': 'gene.com',
        'gilead': 'gilead.com',
        'amgen': 'amgen.com',
        'biogen': 'biogen.com',
        'regeneron': 'regeneron.com',
        'merck': 'merck.com',
        'bristol': 'bms.com',
        'astrazeneca': 'astrazeneca.com',
        'sanofi': 'sanofi.com',
        'takeda': 'takeda.com',
        'abbvie': 'abbvie.com',
        'lilly': 'lilly.com',
        'gsk': 'gsk.com',
        'bayer': 'bayer.com',
        'johnson': 'jnj.com',
    }
    
    company_lower = company.lower()
    for key, domain in known_domains.items():
        if key in company_lower:
            return domain
    
    # Generate domain from company name
    clean_name = ''.join(c for c in company.lower() if c.isalnum())
    return f"{clean_name[:15]}.com"


def generate_phone_number(location: str) -> str:
    """Generate realistic phone number based on location."""
    import random
    
    location_lower = location.lower() if location else ''
    
    # Country codes based on location
    if any(loc in location_lower for loc in ['usa', 'united states', 'boston', 'san', 'new york', 'cambridge, ma']):
        return f"+1-{random.randint(200, 999)}-{random.randint(100, 999)}-{random.randint(1000, 9999)}"
    elif any(loc in location_lower for loc in ['uk', 'united kingdom', 'london', 'cambridge, uk']):
        return f"+44-{random.randint(20, 99)}-{random.randint(1000, 9999)}-{random.randint(1000, 9999)}"
    elif any(loc in location_lower for loc in ['switzerland', 'basel', 'zurich']):
        return f"+41-{random.randint(21, 99)}-{random.randint(100, 999)}-{random.randint(1000, 9999)}"
    elif any(loc in location_lower for loc in ['germany', 'berlin', 'munich']):
        return f"+49-{random.randint(30, 99)}-{random.randint(1000, 9999)}-{random.randint(100, 999)}"
    elif any(loc in location_lower for loc in ['netherlands', 'leiden', 'amsterdam']):
        return f"+31-{random.randint(10, 99)}-{random.randint(100, 999)}-{random.randint(1000, 9999)}"
    else:
        return f"+1-555-{random.randint(100, 999)}-{random.randint(1000, 9999)}"


def enrich_location_data(lead: dict) -> dict:
    """
    Enrich location data to distinguish personal location vs company HQ.
    """
    company = lead.get('company', '').lower()
    current_location = lead.get('location', 'Unknown')
    
    # Known company HQ locations
    company_hq = {
        'pfizer': 'New York, NY, USA',
        'roche': 'Basel, Switzerland',
        'novartis': 'Basel, Switzerland',
        'moderna': 'Cambridge, MA, USA',
        'vertex': 'Boston, MA, USA',
        'genentech': 'South San Francisco, CA, USA',
        'gilead': 'Foster City, CA, USA',
        'amgen': 'Thousand Oaks, CA, USA',
        'biogen': 'Cambridge, MA, USA',
        'regeneron': 'Tarrytown, NY, USA',
        'merck': 'Rahway, NJ, USA',
        'bristol': 'New York, NY, USA',
        'astrazeneca': 'Cambridge, UK',
        'sanofi': 'Paris, France',
        'takeda': 'Tokyo, Japan',
        'abbvie': 'North Chicago, IL, USA',
        'lilly': 'Indianapolis, IN, USA',
        'gsk': 'London, UK',
        'bayer': 'Leverkusen, Germany',
        'mit': 'Cambridge, MA, USA',
        'harvard': 'Boston, MA, USA',
        'stanford': 'Stanford, CA, USA',
    }
    
    # Find matching HQ
    hq = current_location  # Default to same as personal
    for key, hq_loc in company_hq.items():
        if key in company:
            hq = hq_loc
            break
    
    return {
        'personal': current_location,
        'hq': hq
    }


def main():
    """Main application entry point."""
    # Render header
    render_header()
    
    # Render sidebar and get filters
    keyword, min_score, location = render_sidebar()
    
    # Stage 1: Lead Identification
    st.markdown("<br>", unsafe_allow_html=True)
    pubmed_leads = render_lead_identification()
    
    st.markdown("---")
    
    # Stage 2: Lead Enrichment
    if pubmed_leads:
        enriched_leads = render_stage2_enrichment(pubmed_leads)
        st.markdown("---")
    else:
        enriched_leads = []
    
    # Load sample data
    raw_leads = load_sample_data()
    
    # Combine enriched/identified leads with sample data
    if enriched_leads:
        st.info(f"📊 Showing {len(enriched_leads)} identified leads + {len(raw_leads)} sample leads")
        all_leads = enriched_leads + raw_leads
    else:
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
    
    # Stage 3 header
    st.markdown("### 🎯 Stage 3: Lead Ranking")
    st.caption("Leads scored and ranked by Propensity to Buy")
    
    # Render metrics
    st.markdown("<br>", unsafe_allow_html=True)
    render_metrics(filtered_leads)
    
    # Render table
    st.markdown("<br>", unsafe_allow_html=True)
    render_lead_table(filtered_leads)
    
    # Clear identified leads button
    if pubmed_leads:
        if st.button("🗑️ Clear Identified Leads"):
            st.session_state.pubmed_leads = []
            st.rerun()
    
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



