import streamlit as st
from database import get_connection
from sales import get_all_sales


# ─── Database helpers ────────────────────────────────────────────────────────

def get_stats():
    """Fetch summary numbers for the dashboard."""
    conn = get_connection()
    total_sales   = conn.execute("SELECT COALESCE(SUM(total), 0) FROM sales").fetchone()[0]
    num_products  = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    num_customers = conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
    num_orders    = conn.execute("SELECT COUNT(*) FROM sales").fetchone()[0]
    conn.close()
    return total_sales, num_products, num_customers, num_orders


def get_top_products(limit=5):
    """Return top-selling products by total revenue."""
    conn = get_connection()
    import pandas as pd
    df = pd.read_sql_query(
        """
        SELECT p.name AS Product,
               SUM(s.quantity)  AS "Units Sold",
               SUM(s.total)     AS "Revenue (Rs.)"
        FROM sales s
        JOIN products p ON s.product_id = p.id
        GROUP BY p.id
        ORDER BY "Revenue (Rs.)" DESC
        LIMIT ?
        """,
        conn,
        params=(limit,),
    )
    conn.close()
    return df


# ─── Streamlit UI ─────────────────────────────────────────────────────────────

def show_dashboard():
    st.header("📊 Dashboard")
    st.write("Welcome to **MeroPasal** — your simple business management system.")

    # ── Summary cards ──
    total_sales, num_products, num_customers, num_orders = get_stats()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("💰 Total Sales (Rs.)", f"{total_sales:,.2f}")
    col2.metric("📦 Products",           num_products)
    col3.metric("👥 Customers",          num_customers)
    col4.metric("🧾 Total Orders",       num_orders)

    st.divider()

    # ── Top products ──
    st.subheader("🏆 Top Selling Products")
    top_df = get_top_products()
    if top_df.empty:
        st.info("No sales data yet. Record some sales to see top products.")
    else:
        st.dataframe(top_df, use_container_width=True)

    st.divider()

    # ── Recent sales ──
    st.subheader("🕒 Recent Sales (Last 5)")
    sales_df = get_all_sales()
    if sales_df.empty:
        st.info("No sales recorded yet.")
    else:
        st.dataframe(sales_df.head(5), use_container_width=True)
