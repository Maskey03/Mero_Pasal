import streamlit as st
import pandas as pd
from datetime import datetime
from database import get_connection
from products import get_all_products
from customers import get_all_customers


# ─── Database helpers ───────────────────────────────────

def record_sale(product_id, customer_id, quantity, total):
    """Insert a new sale and reduce product stock by the quantity sold."""
    conn = get_connection()
    date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn.execute(
        "INSERT INTO sales (product_id, customer_id, quantity, total, date) VALUES (?, ?, ?, ?, ?)",
        (product_id, customer_id, quantity, total, date),
    )
    # Reduce stock
    conn.execute(
        "UPDATE products SET stock = stock - ? WHERE id = ?",
        (quantity, product_id),
    )
    conn.commit()
    conn.close()


def get_all_sales():
    """Return all sales joined with product and customer names."""
    conn = get_connection()
    df = pd.read_sql_query(
        """
        SELECT
            s.id          AS "Sale ID",
            p.name        AS "Product",
            c.name        AS "Customer",
            s.quantity    AS "Qty",
            s.total       AS "Total (Rs.)",
            s.date        AS "Date"
        FROM sales s
        JOIN products  p ON s.product_id  = p.id
        JOIN customers c ON s.customer_id = c.id
        ORDER BY s.date DESC
        """,
        conn,
    )
    conn.close()
    return df


def get_total_revenue():
    conn = get_connection()
    result = conn.execute("SELECT COALESCE(SUM(total), 0) FROM sales").fetchone()[0]
    conn.close()
    return result


# ─── Streamlit UI ─────────────────────────────────────────────────────────────

def show_sales():
    st.header("🧾 Sales Management")

    tab1, tab2 = st.tabs(["➕ Record Sale", "📋 Sales History"])

    # ── Record Sale ──
    with tab1:
        st.subheader("Record a New Sale")

        products_df  = get_all_products()
        customers_df = get_all_customers()

        if products_df.empty:
            st.warning("⚠️ No products found. Please add products first.")
            return
        if customers_df.empty:
            st.warning("⚠️ No customers found. Please add customers first.")
            return

        # Build dropdown labels
        product_map  = {
            f"{row['name']}  |  Stock: {row['stock']}  |  Rs.{row['price']}": row
            for _, row in products_df.iterrows()
        }
        customer_map = {
            f"{row['name']}  |  {row['phone']}": row['id']
            for _, row in customers_df.iterrows()
        }

        with st.form("record_sale_form"):
            selected_product_label  = st.selectbox("Select Product",  list(product_map.keys()))
            selected_customer_label = st.selectbox("Select Customer", list(customer_map.keys()))
            quantity = st.number_input("Quantity", min_value=1, step=1, value=1)

            # Live total preview inside the form
            product_row = product_map[selected_product_label]
            unit_price  = float(product_row["price"])
            total       = unit_price * quantity
            st.info(f"💰 Unit Price: **Rs.{unit_price:.2f}**  ×  {quantity}  =  **Total: Rs.{total:.2f}**")

            submitted = st.form_submit_button("✅ Record Sale")

        if submitted:
            product_id   = int(product_row["id"])
            customer_id  = customer_map[selected_customer_label]
            stock_avail  = int(product_row["stock"])

            if quantity > stock_avail:
                st.error(f"❌ Not enough stock! Only **{stock_avail}** units available.")
            else:
                record_sale(product_id, customer_id, quantity, total)
                st.success(f"✅ Sale recorded!  Total: **Rs.{total:.2f}**")
                st.rerun()

    # ── Sales History ──
    with tab2:
        st.subheader("All Sales History")
        df = get_all_sales()
        if df.empty:
            st.info("No sales recorded yet.")
        else:
            st.dataframe(df, use_container_width=True)
            revenue = df["Total (Rs.)"].sum()
            st.markdown(f"### 💰 Total Revenue: Rs. {revenue:,.2f}")
            st.caption(f"Total transactions: {len(df)}")
