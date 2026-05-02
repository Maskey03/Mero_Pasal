import streamlit as st
import pandas as pd
from database import get_connection


# ─── Database helpers ────────────────────────────────────────────────────────

def add_customer(name, phone, email, address):
    conn = get_connection()
    conn.execute(
        "INSERT INTO customers (name, phone, email, address) VALUES (?, ?, ?, ?)",
        (name, phone, email, address),
    )
    conn.commit()
    conn.close()


def get_all_customers():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM customers ORDER BY id DESC", conn)
    conn.close()
    return df


def update_customer(cid, name, phone, email, address):
    conn = get_connection()
    conn.execute(
        "UPDATE customers SET name=?, phone=?, email=?, address=? WHERE id=?",
        (name, phone, email, address, cid),
    )
    conn.commit()
    conn.close()


def delete_customer(cid):
    conn = get_connection()
    conn.execute("DELETE FROM customers WHERE id=?", (cid,))
    conn.commit()
    conn.close()


# ─── Streamlit UI ─────────────────────────────────────────────────────────────

def show_customers():
    st.header("👥 Customer Management")

    tab1, tab2, tab3, tab4 = st.tabs(["➕ Add Customer", "📋 View Customers",
                                       "✏️ Update Customer", "🗑️ Delete Customer"])

    # ── Add ──
    with tab1:
        st.subheader("Add New Customer")
        with st.form("add_customer_form", clear_on_submit=True):
            name    = st.text_input("Customer Name *")
            phone   = st.text_input("Phone")
            email   = st.text_input("Email")
            address = st.text_input("Address")
            submitted = st.form_submit_button("➕ Add Customer")

        if submitted:
            if name.strip() == "":
                st.error("Customer name cannot be empty.")
            else:
                add_customer(name.strip(), phone.strip(), email.strip(), address.strip())
                st.success(f"✅ Customer **{name}** added successfully!")

    # ── View ──
    with tab2:
        st.subheader("All Customers")
        df = get_all_customers()
        if df.empty:
            st.info("No customers found. Add some customers first.")
        else:
            st.dataframe(df, use_container_width=True)
            st.caption(f"Total customers: {len(df)}")

    # ── Update ──
    with tab3:
        st.subheader("Update Customer")
        df = get_all_customers()
        if df.empty:
            st.info("No customers available to update.")
        else:
            customer_map = {f"ID {row['id']} — {row['name']}": row['id']
                            for _, row in df.iterrows()}
            selected_label = st.selectbox("Select a customer to update", list(customer_map.keys()),
                                          key="update_customer_select")
            selected_id = customer_map[selected_label]
            row = df[df["id"] == selected_id].iloc[0]

            with st.form("update_customer_form"):
                name    = st.text_input("Customer Name", value=row["name"])
                phone   = st.text_input("Phone",         value=row["phone"]   or "")
                email   = st.text_input("Email",         value=row["email"]   or "")
                address = st.text_input("Address",       value=row["address"] or "")
                submitted = st.form_submit_button("✏️ Update Customer")

            if submitted:
                if name.strip() == "":
                    st.error("Customer name cannot be empty.")
                else:
                    update_customer(selected_id, name.strip(), phone.strip(),
                                    email.strip(), address.strip())
                    st.success("✅ Customer updated successfully!")
                    st.rerun()

    # ── Delete ──
    with tab4:
        st.subheader("Delete Customer")
        df = get_all_customers()
        if df.empty:
            st.info("No customers available to delete.")
        else:
            customer_map = {f"ID {row['id']} — {row['name']}": row['id']
                            for _, row in df.iterrows()}
            selected_label = st.selectbox("Select a customer to delete", list(customer_map.keys()),
                                          key="delete_customer_select")
            selected_id = customer_map[selected_label]
            row = df[df["id"] == selected_id].iloc[0]

            st.warning(f"You are about to delete: **{row['name']}** "
                       f"(Phone: {row['phone']}, Email: {row['email']})")

            if st.button("🗑️ Confirm Delete", type="primary"):
                delete_customer(selected_id)
                st.success("✅ Customer deleted successfully!")
                st.rerun()
