import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import time
import json
from typing import Dict, Any, Optional


# Configuration
API_BASE_URL = "http://localhost:8000"
DEMO_API_KEYS = ["demo_key_123", "test_key_456", "beta_key_789"]

# Page configuration
st.set_page_config(
    page_title="TCPA Compliance API Dashboard",
    page_icon="📞",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .success-box {
        background-color: #e8f5e8;
        border: 1px solid #4caf50;
        border-radius: 0.25rem;
        padding: 1rem;
        margin: 1rem 0;
        box-shadow: 0 2px 4px rgba(76, 175, 80, 0.1);
    }
    .warning-box {
        background-color: #fff3cd;
        border: 1px solid #ffeaa7;
        border-radius: 0.25rem;
        padding: 1rem;
        margin: 1rem 0;
    }
    .error-box {
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        border-radius: 0.25rem;
        padding: 1rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)


class APIClient:
    """Simple API client for the dashboard"""
    
    def __init__(self, base_url: str, api_key: str):
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.session = requests.Session()
        self.session.headers.update({
            'X-API-Key': api_key,
            'Content-Type': 'application/json'
        })
    
    def check_compliance(self, phone_number: str, zip_code: str, area_code: str) -> Dict[str, Any]:
        """Check compliance for a phone number"""
        try:
            response = self.session.post(
                f"{self.base_url}/api/v1/check-compliance",
                json={
                    "phone_number": phone_number,
                    "zip_code": zip_code,
                    "area_code": area_code,
                    "api_key": self.api_key
                },
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e), "status_code": getattr(e.response, 'status_code', None)}
    
    def get_usage_stats(self) -> Dict[str, Any]:
        """Get usage statistics"""
        try:
            response = self.session.get(f"{self.base_url}/api/v1/usage-stats", timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e), "status_code": getattr(e.response, 'status_code', None)}
    
    def get_health(self) -> Dict[str, Any]:
        """Get API health status"""
        try:
            response = self.session.get(f"{self.base_url}/api/v1/health", timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e), "status_code": getattr(e.response, 'status_code', None)}
    
    def get_supported_states(self) -> Dict[str, Any]:
        """Get list of supported states"""
        try:
            response = self.session.get(f"{self.base_url}/api/v1/supported-states", timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e), "status_code": getattr(e.response, 'status_code', None)}
    
    def validate_area_code(self, area_code: str) -> Dict[str, Any]:
        """Validate area code"""
        try:
            response = self.session.post(
                f"{self.base_url}/api/v1/validate-area-code",
                params={"area_code": area_code},
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e), "status_code": getattr(e.response, 'status_code', None)}
    
    def get_all_api_keys_stats(self) -> Dict[str, Any]:
        """Get statistics for all API keys"""
        try:
            response = self.session.get(f"{self.base_url}/api/v1/all-api-keys-stats", timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e), "status_code": getattr(e.response, 'status_code', None)}


def initialize_session_state():
    """Initialize session state variables"""
    if 'api_client' not in st.session_state:
        st.session_state.api_client = None
    if 'selected_api_key' not in st.session_state:
        st.session_state.selected_api_key = None
    if 'compliance_history' not in st.session_state:
        st.session_state.compliance_history = []
    if 'last_refresh' not in st.session_state:
        st.session_state.last_refresh = datetime.now()


def render_sidebar():
    """Render sidebar with configuration"""
    st.sidebar.title("📞 TCPA Compliance Dashboard")
    
    # API Configuration
    st.sidebar.header("API Configuration")
    
    # API Base URL
    api_url = st.sidebar.text_input(
        "API Base URL",
        value=API_BASE_URL,
        help="Base URL for the TCPA Compliance API"
    )
    
    # API Key Selection
    st.sidebar.subheader("API Key")
    api_key = st.sidebar.selectbox(
        "Select API Key",
        options=DEMO_API_KEYS,
        index=0,
        help="Choose an API key for testing"
    )
    
    # Custom API Key
    custom_api_key = st.sidebar.text_input(
        "Or enter custom API key",
        type="password",
        help="Enter a custom API key"
    )
    
    # Use custom key if provided
    if custom_api_key:
        api_key = custom_api_key
    
    # Initialize API client
    if api_key:
        st.session_state.api_client = APIClient(api_url, api_key)
        st.session_state.selected_api_key = api_key
    
    # API Key Info
    if st.session_state.api_client:
        with st.sidebar.expander("API Key Info", expanded=False):
            try:
                health = st.session_state.api_client.get_health()
                if "error" not in health:
                    st.success("✅ API is healthy")
                    st.json(health)
                else:
                    st.error(f"❌ API Error: {health.get('error', 'Unknown error')}")
            except Exception as e:
                st.error(f"❌ Connection Error: {str(e)}")
    
    # Refresh button
    if st.sidebar.button("🔄 Refresh Dashboard", type="primary"):
        st.session_state.last_refresh = datetime.now()
        st.rerun()
    
    st.sidebar.markdown("---")
    st.sidebar.info(f"Last refreshed: {st.session_state.last_refresh.strftime('%H:%M:%S')}")


def render_metrics():
    """Render key metrics"""
    if not st.session_state.api_client:
        st.warning("⚠️ Please configure API key in sidebar")
        return
    
    # Get usage stats
    usage_stats = st.session_state.api_client.get_usage_stats()
    
    if "error" not in usage_stats:
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="Total Requests",
                value=usage_stats.get("total_requests", 0),
                delta=None
            )
        
        with col2:
            st.metric(
                label="Requests Today",
                value=usage_stats.get("requests_today", 0),
                delta=None
            )
        
        with col3:
            st.metric(
                label="Requests This Hour",
                value=usage_stats.get("requests_this_hour", 0),
                delta=None
            )
        
        with col4:
            avg_per_min = usage_stats.get("average_requests_per_minute", 0)
            st.metric(
                label="Avg Requests/Min",
                value=f"{avg_per_min:.2f}",
                delta=None
            )
        
        # Status counts
        status_counts = usage_stats.get("status_counts", {})
        if status_counts:
            st.subheader("Request Status Distribution")
            
            # Create DataFrame for chart
            df_status = pd.DataFrame(list(status_counts.items()), columns=['Status', 'Count'])
            
            # Pie chart
            fig_pie = px.pie(
                df_status,
                values='Count',
                names='Status',
                title='Request Status Distribution'
            )
            st.plotly_chart(fig_pie, width='stretch')
    else:
        st.error(f"❌ Failed to load usage stats: {usage_stats.get('error', 'Unknown error')}")
    
    # API Keys Statistics Section
    st.subheader("🔑 API Keys Statistics")
    
    all_api_stats = st.session_state.api_client.get_all_api_keys_stats()
    
    if "error" not in all_api_stats:
        api_keys_data = all_api_stats.get("api_keys", {})
        
        if api_keys_data:
            # Create DataFrame for API keys comparison
            api_data = []
            for api_key, stats in api_keys_data.items():
                compliance_requests = stats.get("compliance_check_requests", 0)
                total_requests = stats.get("total_requests", 0)
                last_request = stats.get("last_request_time", None)
                
                api_data.append({
                    "API Key": api_key,
                    "Compliance Checks": compliance_requests,
                    "Total Requests": total_requests,
                    "Requests Today": stats.get("requests_today", 0),
                    "Last Request": last_request[:19] if last_request else "Never"
                })
            
            df_api_keys = pd.DataFrame(api_data)
            
            # Sort by compliance checks (most important)
            df_api_keys = df_api_keys.sort_values("Compliance Checks", ascending=False)
            
            # Display the table
            st.markdown("### 📊 POST /check-compliance Requests per API Key")
            st.dataframe(df_api_keys, width='stretch')
            
            # Create a bar chart for compliance checks
            fig_bar = px.bar(
                df_api_keys,
                x="API Key",
                y="Compliance Checks",
                title="Compliance Check Requests by API Key",
                color="Compliance Checks",
                color_continuous_scale="viridis"
            )
            fig_bar.update_layout(showlegend=False)
            st.plotly_chart(fig_bar, width='stretch')
            
            # Summary statistics
            total_compliance_checks = df_api_keys["Compliance Checks"].sum()
            total_all_requests = df_api_keys["Total Requests"].sum()
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Compliance Checks", total_compliance_checks)
            with col2:
                st.metric("Total All Requests", total_all_requests)
            with col3:
                compliance_percentage = (total_compliance_checks / total_all_requests * 100) if total_all_requests > 0 else 0
                st.metric("Compliance % of Total", f"{compliance_percentage:.1f}%")
        else:
            st.info("No API keys have been used yet.")
    else:
        st.error(f"❌ Failed to load API keys stats: {all_api_stats.get('error', 'Unknown error')}")


def render_compliance_tester():
    """Render compliance testing interface"""
    st.header("🧪 Compliance Testing")
    
    if not st.session_state.api_client:
        st.warning("⚠️ Please configure API key in sidebar")
        return
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Test Compliance Check")
        
        # Input fields
        phone_number = st.text_input(
            "Phone Number",
            placeholder="5551234567",
            help="Enter 10-digit US phone number"
        )
        
        zip_code = st.text_input(
            "ZIP Code",
            placeholder="10001",
            help="Enter 5-digit ZIP code"
        )
        
        area_code = st.text_input(
            "Area Code",
            placeholder="212",
            help="Enter 3-digit area code"
        )
        
        # Test button
        if st.button("🔍 Check Compliance", type="primary"):
            if phone_number and zip_code and area_code:
                with st.spinner("Checking compliance..."):
                    result = st.session_state.api_client.check_compliance(
                        phone_number, zip_code, area_code
                    )
                    
                    # Add to history
                    st.session_state.compliance_history.insert(0, {
                        "timestamp": datetime.now(),
                        "phone": phone_number,
                        "zip": zip_code,
                        "area_code": area_code,
                        "result": result
                    })
                    
                    # Keep only last 10 results
                    st.session_state.compliance_history = st.session_state.compliance_history[:10]
                    
                    # Display result
                    if "error" not in result:
                        status = result.get("status", "unknown")
                        recommendation = result.get("recommendation", "unknown")
                        
                        # Get quiet hours info for display
                        quiet_hours = result.get("quiet_hours", {})
                        current_day = quiet_hours.get("current_day", "Unknown")
                        mon_fri_window = quiet_hours.get("mon_fri_allowed", "08:00-21:00")
                        timezone = result.get("timezone", "")
                        state = result.get("state", "")
                        
                        if status == "allowed":
                            st.success("✅ Compliance Check Result")
                            st.markdown(f"""
                            <div class="success-box">
                                <h4>✅ Calling/Texting ALLOWED</h4>
                                <p><strong>Recommendation:</strong> {recommendation}</p>
                                <p><strong>Message:</strong> {result.get('message', '')}</p>
                                <p><strong>State:</strong> {state}</p>
                                <p><strong>Timezone:</strong> {timezone}</p>
                                <p><strong>Current Local Time:</strong> {result.get('current_local_time', '')}</p>
                                <p><strong>Today ({current_day}):</strong> {mon_fri_window}</p>
                            </div>
                            """, unsafe_allow_html=True)
                        elif status == "quiet_hours":
                            st.warning("⚠️ Compliance Check Result")
                            st.markdown(f"""
                            <div class="warning-box">
                                <h4>⚠️ Quiet Hours in Effect</h4>
                                <p><strong>Recommendation:</strong> {recommendation}</p>
                                <p><strong>Message:</strong> {result.get('message', '')}</p>
                                <p><strong>State:</strong> {state}</p>
                                <p><strong>Timezone:</strong> {timezone}</p>
                                <p><strong>Current Local Time:</strong> {result.get('current_local_time', '')}</p>
                                <p><strong>Next Allowed Time:</strong> {result.get('next_allowed_time', '')}</p>
                                <p><strong>Today ({current_day}):</strong> {mon_fri_window}</p>
                            </div>
                            """, unsafe_allow_html=True)
                        else:
                            st.error("❌ Compliance Check Result")
                            st.markdown(f"""
                            <div class="error-box">
                                <h4>❌ Compliance Check Failed</h4>
                                <p><strong>Status:</strong> {status}</p>
                                <p><strong>Message:</strong> {result.get('message', '')}</p>
                                <p><strong>State:</strong> {state}</p>
                                <p><strong>Timezone:</strong> {timezone}</p>
                                <p><strong>Current Local Time:</strong> {result.get('current_local_time', '')}</p>
                                <p><strong>Today ({current_day}):</strong> {mon_fri_window}</p>
                            </div>
                            """, unsafe_allow_html=True)
                        
                        # Show quiet hours details
                        if quiet_hours:
                            with st.expander("📊 Full Quiet Hours Details"):
                                st.json(quiet_hours)
                    else:
                        st.error(f"❌ API Error: {result.get('error', 'Unknown error')}")
            else:
                st.error("❌ Please fill in all fields")
    
    with col2:
        st.subheader("Quick Test Examples")
        
        # Example buttons
        examples = [
            ("New York, NY", "2125551234", "10001", "212"),
            ("Los Angeles, CA", "3105555678", "90210", "310"),
            ("Chicago, IL", "3125559012", "60601", "312"),
            ("Houston, TX", "7135553456", "77001", "713"),
        ]
        
        for city, phone, zip_code, area_code in examples:
            if st.button(f"📍 {city}", key=f"example_{city}"):
                st.session_state.example_phone = phone
                st.session_state.example_zip = zip_code
                st.session_state.example_area = area_code
                st.rerun()
        
        # Load example data if available
        if hasattr(st.session_state, 'example_phone'):
            st.info(f"Loaded example: {st.session_state.example_phone}")
    
    # History
    if st.session_state.compliance_history:
        st.subheader("📜 Recent Test History")
        
        history_df = pd.DataFrame([
            {
                "Time": entry["timestamp"].strftime("%H:%M:%S"),
                "Phone": entry["phone"],
                "ZIP": entry["zip"],
                "Area": entry["area_code"],
                "Status": entry["result"].get("status", "unknown"),
                "State": entry["result"].get("state", "unknown")
            }
            for entry in st.session_state.compliance_history
        ])
        
        st.dataframe(history_df, width='stretch')


def render_api_info():
    """Render API information and documentation"""
    st.header("📚 API Information")
    
    if not st.session_state.api_client:
        st.warning("⚠️ Please configure API key in sidebar")
        return
    
    # Supported states
    with st.expander("🗺️ Supported States", expanded=False):
        states_result = st.session_state.api_client.get_supported_states()
        
        if "error" not in states_result:
            states = states_result.get("supported_states", [])
            st.info(f"Total supported states: {len(states)}")
            
            # Display states in columns
            cols = st.columns(3)
            for i, state in enumerate(sorted(states)):
                with cols[i % 3]:
                    st.write(f"• {state}")
        else:
            st.error(f"❌ Failed to load states: {states_result.get('error', 'Unknown error')}")
    
    # Area code validator
    st.subheader("🔍 Area Code Validator")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        test_area_code = st.text_input(
            "Test Area Code",
            placeholder="212",
            max_chars=3
        )
        
        if st.button("Validate Area Code"):
            if test_area_code and len(test_area_code) == 3:
                with st.spinner("Validating..."):
                    result = st.session_state.api_client.validate_area_code(test_area_code)
                    
                    if "error" not in result:
                        is_valid = result.get("is_valid", False)
                        
                        if is_valid:
                            st.success(f"✅ Area code {test_area_code} is valid")
                            
                            # Show details
                            details = {
                                "State": result.get("state", "Unknown"),
                                "Timezone": result.get("timezone", "Unknown"),
                                "Mon-Fri": result.get("mon_fri_window", "Unknown"),
                                "Saturday": result.get("sat_window", "Unknown"),
                                "Sunday": result.get("sun_window", "Unknown")
                            }
                            
                            for key, value in details.items():
                                st.write(f"**{key}:** {value}")
                        else:
                            st.error(f"❌ Area code {test_area_code} is not supported")
                    else:
                        st.error(f"❌ Validation error: {result.get('error', 'Unknown error')}")
            else:
                st.error("❌ Please enter a valid 3-digit area code")
    
    with col2:
        st.info("""
        **Area Code Validation Tips:**
        - Enter a 3-digit US area code
        - The system will check if it's supported
        - If valid, you'll see state and timezone info
        - Some area codes may cross state boundaries
        """)


def main():
    """Main application function"""
    initialize_session_state()
    
    # Render sidebar
    render_sidebar()
    
    # Main content
    st.title("📞 TCPA Compliance API Dashboard")
    
    # Tabs
    tab1, tab2, tab3 = st.tabs(["📊 Dashboard", "🧪 Testing", "📚 API Info"])
    
    with tab1:
        render_metrics()
    
    with tab2:
        render_compliance_tester()
    
    with tab3:
        render_api_info()
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666;'>
        <p>TCPA Compliance API Dashboard | Built with Streamlit</p>
        <p>Check calling/texting compliance with US state quiet hours regulations</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
