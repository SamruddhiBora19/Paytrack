import streamlit as st
import pandas as pd
from database import (
    create_tables, add_customer, get_customers, add_scheme, get_schemes_by_customer,
    add_payment, get_payments
)

# ---- CUSTOM STYLE (background etc) ----
st.markdown(
    """
    <style>
        /* App background */
        .stApp {
            background-color: #f4f6fa;
            font-family: "Segoe UI", sans-serif;
        }

        /* Headings */
        h1, h2, h3, label, .stMarkdown, .stText {
            color: #2c3e50 !important;
            font-weight: 600;
        }

        /* Center the main app title */
        h1 {
            text-align: center;
            margin-bottom: 25px;
        }

        /* Input fields */
        .stTextInput input,
        .stNumberInput input,
        .stDateInput input,
        textarea {
            background-color: #ffffff !important;
            color: #2c3e50 !important;
            border-radius: 6px !important;
            border: 1px solid #dcdde1 !important;
            padding: 8px !important;
        }

        /* Centered form cards */
        .stForm {
            max-width: 600px;
            margin: auto;
            background: #ffffff;
            padding: 20px 25px;
            border-radius: 12px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.05);
        }

        /* Tabs */
        .stTabs [role="tablist"] {
            justify-content: center;
        }
        .stTabs [role="tab"] {
            font-weight: 600;
            color: #34495e;
            border: none !important;  /* remove default red underline */
        }
        .stTabs [role="tab"][aria-selected="true"] {
            border-bottom: 3px solid #1a73e8 !important;
            color: #1a73e8 !important;
        }
        .stTabs [role="tab"]:focus {
            box-shadow: none !important; /* remove red focus outline */
        }

        /* Center tab content titles (like Register Customer) */
        .stTabs [role="tabpanel"] h2 {
            text-align: center;
            margin-top: 20px;
            margin-bottom: 20px;
            color: #2c3e50 !important;
        }

        /* Buttons */
        .stButton>button {
            background-color: #1a73e8;
            color: white;
            border-radius: 6px;
            padding: 8px 20px;
            border: none;
        }
        .stButton>button:hover {
            background-color: #155ab6;
        }
    </style>
    """,
    unsafe_allow_html=True
)

# ---- APP TITLE ----

st.title("SchemeBook")

# Initialize DB
create_tables()

st.set_page_config(page_title="Scheme Management", layout="wide")

# menu = ["Registration", "Payments", "Reports"]
# choice = st.sidebar.selectbox("Menu", menu)

tab1, tab2, tab3 = st.tabs(["Register Customer", "Add Payment", "View Records"])

with tab1:
    st.header("Register Customer")
# if choice == "Registration":
#     st.header("Customer Registration & Scheme")
    with st.form("registration_form"):
        st.subheader("Customer Info")
        name = st.text_input("Name")
        phone = st.text_input("Phone")
        email = st.text_input("Email")
        address = st.text_area("Address")

        st.subheader("Scheme Info")
        scheme_name = st.text_input("Scheme Name")
        start_date = st.date_input("Start Date")
        months = st.number_input("Number of Months", min_value=1, step=1)
        total_amount = st.number_input("Total Amount", min_value=0.0, step=100.0)

        submitted = st.form_submit_button("Register")
        if submitted:
            add_customer(name, phone, email, address)
            customers = get_customers()
            customer_id = customers[-1][0]  # last added
            add_scheme(customer_id, scheme_name, str(start_date), months, total_amount)
            st.success(f"Customer {name} registered with scheme {scheme_name}")

# elif choice == "Payments":
with tab2:
    st.header("Add Payment")
    # st.header("Record Payment")
    customers = get_customers()
    customer_dict = {name: cid for cid, name in customers}
    customer_name = st.selectbox("Select Customer", list(customer_dict.keys()))
    customer_id = customer_dict[customer_name]

    schemes = get_schemes_by_customer(customer_id)
    scheme_dict = {sname: sid for sid, sname in schemes}
    scheme_name = st.selectbox("Select Scheme", list(scheme_dict.keys()))
    scheme_id = scheme_dict[scheme_name]

    payment_date = st.date_input("Payment Date")
    amount = st.number_input("Amount", min_value=0.0, step=100.0)
    notes = st.text_area("Notes")

    if st.button("Add Payment"):
        add_payment(customer_id, scheme_id, str(payment_date), amount, notes)
        st.success("Payment recorded successfully!")

# elif choice == "Reports":
with tab3:
    st.header("View Records")
    # st.header("Reports & History")
    data = get_payments()
    df = pd.DataFrame(data, columns=["Customer", "Scheme", "Payment Date", "Amount Paid", "Notes"])
    st.dataframe(df)
