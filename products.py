import streamlit as st
import pandas as pd
from database import get_connection


# ─── Database helpers ────────────────────────────────────────────────────────

def add_product(name, category, price, stock):
    conn = get_connection()
    conn.execute(
        "INSERT INTO products (name, category, price, stock) VALUES (?, ?, ?, ?)",
        (name, category, price, stock),
    )
    conn.commit()
    conn.close()


def get_all_products():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM products ORDER BY id DESC", conn)
    conn.close()
    return df


def update_product(pid, name, category, price, stock):
    conn = get_connection()
    conn.execute(
        "UPDATE products SET name=?, category=?, price=?, stock=? WHERE id=?",
        (name, category, price, stock, pid),
    )
    conn.commit()
    conn.close()


def delete_product(pid):
    conn = get_connection()
    conn.execute("DELETE FROM products WHERE id=?", (pid,))
    conn.commit()
    conn.close()


# ─── Streamlit UI ─────────────────────────────────────────────────────────────

def show_products():
    st.header("📦 Product Management")

    tab1, tab2, tab3, tab4 = st.tabs(["➕ Add Product", "📋 View Products",
                                       "✏️ Update Product", "🗑️ Delete Product"])

    # ── Add ──
    with tab1:
        st.subheader("Add New Product")
        with st.form("add_product_form", clear_on_submit=True):
            name     = st.text_input("Product Name *")
            category = st.text_input("Category")
            price    = st.number_input("Price (Rs.)", min_value=0.0, step=1.0, format="%.2f")
            stock    = st.number_input("Stock Quantity", min_value=0, step=1)
            submitted = st.form_submit_button("➕ Add Product")

        if submitted:
            if name.strip() == "":
                st.error("Product name cannot be empty.")
            else:
                add_product(name.strip(), category.strip(), price, stock)
                st.success(f"✅ Product **{name}** added successfully!")

    # ── View ──
    with tab2:
        st.subheader("All Products")
        df = get_all_products()
        if df.empty:
            st.info("No products found. Add some products first.")
        else:
            st.dataframe(df, use_container_width=True)
            st.caption(f"Total products: {len(df)}")

    # ── Update ──
    with tab3:
        st.subheader("Update Product")
        df = get_all_products()
        if df.empty:
            st.info("No products available to update.")
        else:
            product_map = {f"ID {row['id']} — {row['name']}": row['id']
                           for _, row in df.iterrows()}
            selected_label = st.selectbox("Select a product to update", list(product_map.keys()),
                                          key="update_product_select")
            selected_id = product_map[selected_label]
            row = df[df["id"] == selected_id].iloc[0]

            with st.form("update_product_form"):
                name     = st.text_input("Product Name",     value=row["name"])
                category = st.text_input("Category",         value=row["category"] or "")
                price    = st.number_input("Price (Rs.)",    value=float(row["price"]),
                                           min_value=0.0, step=1.0, format="%.2f")
                stock    = st.number_input("Stock Quantity", value=int(row["stock"]),
                                           min_value=0, step=1)
                submitted = st.form_submit_button("✏️ Update Product")

            if submitted:
                if name.strip() == "":
                    st.error("Product name cannot be empty.")
                else:
                    update_product(selected_id, name.strip(), category.strip(), price, stock)
                    st.success("✅ Product updated successfully!")
                    st.rerun()

    # ── Delete ──
    with tab4:
        st.subheader("Delete Product")
        df = get_all_products()
        if df.empty:
            st.info("No products available to delete.")
        else:
            product_map = {f"ID {row['id']} — {row['name']}": row['id']
                           for _, row in df.iterrows()}
            selected_label = st.selectbox("Select a product to delete", list(product_map.keys()),
                                          key="delete_product_select")
            selected_id = product_map[selected_label]
            row = df[df["id"] == selected_id].iloc[0]

            st.warning(f"You are about to delete: **{row['name']}** "
                       f"(Category: {row['category']}, Price: Rs.{row['price']}, Stock: {row['stock']})")

            if st.button("🗑️ Confirm Delete", type="primary"):
                delete_product(selected_id)
                st.success("✅ Product deleted successfully!")
                st.rerun()
