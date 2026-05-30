import streamlit as st
import plotly.express as px
import httpx

# Page config
st.set_page_config(
    page_title = "AI Code Reviewer Dashboard",
    page_icon  = "🤖",
    layout     = "wide"
)

# Custom CSS
st.markdown("""
<style>
    .metric-card {
        background: #1e1e2e;
        padding: 20px;
        border-radius: 10px;
        text-align: center;
    }
    .big-number {
        font-size: 48px;
        font-weight: bold;
        color: #89b4fa;
    }
</style>
""", unsafe_allow_html=True)

# Title
st.title("🤖 AI Code Reviewer Dashboard")
st.markdown("Real-time metrics from your automated code reviews")
st.divider()

# Fetch data from API
@st.cache_data(ttl=30)  # refresh every 30 seconds
def fetch_metrics():
    try:
        response = httpx.get("http://localhost:8000/metrics", timeout=5)
        return response.json()
    except:
        return None

@st.cache_data(ttl=30)
def fetch_reviews():
    try:
        response = httpx.get("http://localhost:8000/reviews", timeout=5)
        return response.json()
    except:
        return []

# Load data
metrics = fetch_metrics()
reviews = fetch_reviews()

# ── TOP METRICS ROW ──────────────────────────────────
col1, col2, col3, col4 = st.columns(4)

if metrics:
    with col1:
        st.metric(
            label = "📋 Total PRs Reviewed",
            value = metrics.get("total_prs", 0)
        )
    with col2:
        st.metric(
            label = "🐛 Total Issues Found",
            value = metrics.get("total_issues", 0)
        )
    with col3:
        st.metric(
            label = "⭐ Average Score",
            value = f"{metrics.get('avg_score', 0):.0f}/100"
        )
    with col4:
        st.metric(
            label = "🔴 Critical Issues",
            value = metrics.get("critical_issues", 0)
        )
else:
    st.warning("⚠️ Could not load metrics — make sure the API is running!")

st.divider()

# ── CHARTS ROW ───────────────────────────────────────
col1, col2 = st.columns(2)

with col1:
    st.subheader("📊 Issues by Severity")
    if metrics:
        severity_data = {
            "Severity" : ["Critical", "Warning", "Info"],
            "Count"    : [
                metrics.get("critical_issues", 0),
                metrics.get("warning_issues",  0),
                metrics.get("info_issues",     0)
            ],
            "Color"    : ["#f38ba8", "#f9e2af", "#89b4fa"]
        }
        fig = px.pie(
            severity_data,
            values = "Count",
            names  = "Severity",
            color  = "Severity",
            color_discrete_map = {
                "Critical": "#f38ba8",
                "Warning" : "#f9e2af",
                "Info"    : "#89b4fa"
            }
        )
        fig.update_layout(
            paper_bgcolor = "rgba(0,0,0,0)",
            font_color    = "white"
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No data available yet")

with col2:
    st.subheader("⭐ Review Scores Over Time")
    if reviews:
        scores = [r.get("score", 0) for r in reviews]
        dates  = [r.get("created_at", "")[:10] for r in reviews]
        fig = px.line(
            x     = dates,
            y     = scores,
            title = "Score Trend",
            labels = {"x": "Date", "y": "Score"}
        )
        fig.update_layout(
            paper_bgcolor = "rgba(0,0,0,0)",
            font_color    = "white",
            yaxis_range   = [0, 100]
        )
        fig.add_hline(
            y           = 80,
            line_dash   = "dash",
            line_color  = "green",
            annotation_text = "Good threshold"
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No reviews yet — trigger a PR review first!")

st.divider()

# ── RECENT REVIEWS TABLE ─────────────────────────────
st.subheader("📋 Recent Reviews")

if reviews:
    for review in reviews[:10]:
        score = review.get("score", 0)

        # Color based on score
        if score >= 80:
            color = "🟢"
        elif score >= 60:
            color = "🟡"
        else:
            color = "🔴"

        with st.expander(
            f"{color} PR #{review.get('pr_number')} — "
            f"{review.get('repo_name')} — "
            f"Score: {score}/100 — "
            f"{review.get('total_issues', 0)} issues"
        ):
            col1, col2, col3 = st.columns(3)
            col1.metric("Score",  f"{score}/100")
            col2.metric("Issues", review.get("total_issues", 0))
            col3.metric("Author", review.get("author", "unknown"))
else:
    st.info("No reviews yet! Open a PR in your test repo to see data here.")

st.divider()

# ── FEEDBACK SECTION ─────────────────────────────────
st.subheader("💬 Was This Review Helpful?")
st.markdown("Help improve the AI by rating review quality")

col1, col2 = st.columns(2)
with col1:
    if st.button("👍 Yes, helpful!", use_container_width=True):
        st.success("Thanks for the feedback! 🎉")
with col2:
    if st.button("👎 Not helpful", use_container_width=True):
        st.error("Sorry to hear that. We'll improve! 🔧")

# Auto refresh
st.markdown("---")
st.caption("Dashboard refreshes every 30 seconds automatically")
if st.button("🔄 Refresh Now"):
    st.cache_data.clear()
    st.rerun()