import streamlit as st
import os

# Import our own modules
from database import init_db
from dashboard import show_dashboard
from products import show_products
from customers import show_customers
from sales import show_sales


# ─── Load custom CSS ────────────────

def load_css():
    css_path = os.path.join(os.path.dirname(__file__), "style.css")
    if os.path.exists(css_path):
        with open(css_path) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


# ─── Page config ──────────────────────────

st.set_page_config(
    page_title="MeroPasal",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Load CSS styling
load_css()

init_db()


# ─── Sidebar navigation ───────────────────

st.sidebar.markdown('<div class="sidebar-title">🛒 MeroPasal</div>', unsafe_allow_html=True)
st.sidebar.markdown("*Simple Business Management*")
st.sidebar.divider()

menu = st.sidebar.selectbox(
    "Go to",
    options=[
        "📊 Dashboard",
        "📦 Products",
        "👥 Customers",
        "🧾 Sales",
    ],
)

st.sidebar.divider()
st.sidebar.caption("Made in Nepal with by [Maskey]")


# ─── Page routing ────────────────

if menu == "📊 Dashboard":
    show_dashboard()

elif menu == "📦 Products":
    show_products()

elif menu == "👥 Customers":
    show_customers()

elif menu == "🧾 Sales":
    show_sales()
