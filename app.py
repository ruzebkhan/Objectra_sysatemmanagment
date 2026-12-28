
import streamlit as st
import sqlite3
from datetime import date, datetime
from pathlib import Path

# =====================================================
# OBJECTRA OMS | BUSINESS MANAGEMENT SYSTEM
# Version 1.0
# =====================================================

st.set_page_config(
    page_title="OBJECTRA | Business OS",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded"
)

DB_PATH = Path(__file__).parent / "objectra.db"


# ---------------- DATABASE ----------------

def get_db():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with get_db() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT,
            price REAL NOT NULL DEFAULT 0,
            cost REAL NOT NULL DEFAULT 0,
            stock INTEGER NOT NULL DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT,
            address TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_no TEXT UNIQUE NOT NULL,
            customer_id INTEGER,
            customer_name TEXT NOT NULL,
            phone TEXT,
            product_id INTEGER,
            product_name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            total REAL NOT NULL,
            paid REAL NOT NULL DEFAULT 0,
            status TEXT NOT NULL DEFAULT 'Pending',
            order_date TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(customer_id) REFERENCES customers(id),
            FOREIGN KEY(product_id) REFERENCES products(id)
        );

        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT,
            amount REAL NOT NULL,
            expense_date TEXT NOT NULL,
            note TEXT
        );
        """)
        conn.commit()


init_db()


# ---------------- HELPERS ----------------

def fetch_all(query, params=()):
    with get_db() as conn:
        return [dict(row) for row in conn.execute(query, params).fetchall()]


def execute(query, params=()):
    with get_db() as conn:
        cur = conn.execute(query, params)
        conn.commit()
        return cur.lastrowid


def money(value):
    return f"₹{float(value or 0):,.2f}"


def order_number():
    return "OBJ-" + datetime.now().strftime("%y%m%d%H%M%S")


def get_stats():
    with get_db() as conn:
        total_orders = conn.execute(
            "SELECT COUNT(*) FROM orders"
        ).fetchone()[0]

        revenue = conn.execute(
            "SELECT COALESCE(SUM(paid), 0) FROM orders"
        ).fetchone()[0]

        pending = conn.execute(
            "SELECT COALESCE(SUM(total-paid), 0) FROM orders"
        ).fetchone()[0]

        expenses = conn.execute(
            "SELECT COALESCE(SUM(amount), 0) FROM expenses"
        ).fetchone()[0]

        products = conn.execute(
            "SELECT COUNT(*) FROM products"
        ).fetchone()[0]

        low_stock = conn.execute(
            "SELECT COUNT(*) FROM products WHERE stock <= 5"
        ).fetchone()[0]

    return total_orders, revenue, pending, expenses, products, low_stock


# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>
    .stApp {
        background: #f6f6f4;
        color: #171717;
    }

    [data-testid="stSidebar"] {
        background: #171717;
    }

    [data-testid="stSidebar"] * {
        color: #ffffff !important;
    }

    .brand {
        font-size: 27px;
        font-weight: 800;
        letter-spacing: 5px;
        color: #171717;
        padding: 8px 0 0 0;
    }

    .subtitle {
        font-size: 10px;
        letter-spacing: 3px;
        color: #777;
        margin-bottom: 25px;
    }

    .metric-card {
        background: white;
        border: 1px solid #e8e8e5;
        border-radius: 12px;
        padding: 20px;
        min-height: 120px;
    }

    .metric-label {
        color: #777;
        font-size: 12px;
        letter-spacing: 1px;
        text-transform: uppercase;
    }

    .metric-value {
        color: #171717;
        font-size: 27px;
        font-weight: 700;
        margin-top: 10px;
    }

    .section-title {
        font-size: 21px;
        font-weight: 700;
        color: #171717;
        margin-top: 20px;
        margin-bottom: 12px;
    }

    div.stButton > button {
        background: #171717;
        color: white;
        border-radius: 7px;
        border: 1px solid #171717;
        min-height: 40px;
    }

    div.stButton > button:hover {
        background: #333;
        color: white;
        border-color: #333;
    }

    [data-testid="stMetric"] {
        background: white;
        padding: 16px;
        border: 1px solid #e8e8e5;
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)


# ---------------- SIDEBAR ----------------

with st.sidebar:
    st.markdown(
        "<h1 style='letter-spacing:5px;font-size:27px;'>OBJECTRA</h1>",
        unsafe_allow_html=True
    )
    st.caption("BUSINESS MANAGEMENT SYSTEM")
    st.divider()

    page = st.radio(
        "WORKSPACE",
        [
            "Dashboard",
            "Orders",
            "Customers",
            "Products & Inventory",
            "Expenses",
            "Reports"
        ],
        label_visibility="visible"
    )

    st.divider()
    st.caption("OBJECTRA OMS  •  VERSION 1.0")
    st.caption("Your business. Under control.")


# ---------------- HEADER ----------------

st.markdown(
    '<div class="brand">OBJECTRA</div>'
    '<div class="subtitle">BUSINESS MANAGEMENT SYSTEM</div>',
    unsafe_allow_html=True
)

st.markdown(f"**{page}**  ·  {date.today().strftime('%d %B %Y')}")
st.divider()


# =====================================================
# DASHBOARD
# =====================================================

if page == "Dashboard":

    total_orders, revenue, pending, expenses, products, low_stock = get_stats()

    st.title("Business Overview")
    st.caption("Your business performance at a glance.")

    cols = st.columns(4)

    metrics = [
        ("TOTAL ORDERS", total_orders),
        ("COLLECTED REVENUE", money(revenue)),
        ("OUTSTANDING", money(pending)),
        ("TOTAL EXPENSES", money(expenses))
    ]

    for col, (label, value) in zip(cols, metrics):
        with col:
            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-label">{label}</div>
                    <div class="metric-value">{value}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.markdown('<div class="section-title">Business Insights</div>',
                unsafe_allow_html=True)

    c1, c2 = st.columns(2)

    with c1:
        st.metric("Products in Catalogue", products)

    with c2:
        st.metric("Low Stock Products", low_stock)

    st.markdown('<div class="section-title">Recent Orders</div>',
                unsafe_allow_html=True)

    recent = fetch_all("""
        SELECT order_no, customer_name, product_name,
               total, paid, status, order_date
        FROM orders
        ORDER BY id DESC LIMIT 10
    """)

    if recent:
        st.dataframe(recent, use_container_width=True, hide_index=True)
    else:
        st.info("No orders yet. Create your first order from the Orders section.")

    st.caption(
        "Note: Collected revenue means payments received, not total order value."
    )


# =====================================================
# ORDERS
# =====================================================

elif page == "Orders":

    st.title("Order Management")
    st.caption("Create, track and manage customer orders.")

    tab1, tab2 = st.tabs(["＋ New Order", "All Orders"])

    with tab1:
        products_list = fetch_all(
            "SELECT * FROM products ORDER BY name"
        )
        customers_list = fetch_all(
            "SELECT * FROM customers ORDER BY name"
        )

        with st.form("new_order_form"):

            st.subheader("Order Information")

            customer_mode = st.radio(
                "Customer",
                ["Existing Customer", "New Customer"],
                horizontal=True
            )

            customer_id = None

            if customer_mode == "Existing Customer":
                if customers_list:
                    customer_options = {
                        f"{c['name']} — {c['phone'] or 'No phone'}": c
                        for c in customers_list
                    }
                    selected_customer = st.selectbox(
                        "Select Customer",
                        list(customer_options.keys())
                    )
                    customer = customer_options[selected_customer]
                    customer_name = customer["name"]
                    phone = customer["phone"] or ""
                    customer_id = customer["id"]
                else:
                    st.warning("No customers found. Add a customer first.")
                    customer_name = ""
                    phone = ""
            else:
                customer_name = st.text_input("Customer Name")
                phone = st.text_input("Phone Number")

            st.divider()

            if products_list:
                product_options = {
                    f"{p['name']} | {money(p['price'])} | Stock: {p['stock']}": p
                    for p in products_list
                }

                selected_product = st.selectbox(
                    "Select Product",
                    list(product_options.keys())
                )
                product = product_options[selected_product]

                quantity = st.number_input(
                    "Quantity", min_value=1, value=1, step=1
                )

                unit_price = st.number_input(
                    "Selling Price (₹)",
                    min_value=0.0,
                    value=float(product["price"]),
                    step=10.0
                )

                total = quantity * unit_price
                st.write(f"**Order Total: {money(total)}**")

                paid = st.number_input(
                    "Amount Received (₹)",
                    min_value=0.0,
                    max_value=float(total),
                    value=0.0,
                    step=10.0
                )

                status = st.selectbox(
                    "Order Status",
                    ["Pending", "Confirmed", "Processing",
                     "Shipped", "Delivered", "Cancelled"]
                )

                submitted = st.form_submit_button(
                    "Create Order", use_container_width=True
                )

                if submitted:
                    if not customer_name.strip():
                        st.error("Customer name is required.")

                    elif quantity > product["stock"]:
                        st.error("Insufficient stock available.")

                    else:
                        with get_db() as conn:
                            cur = conn.execute("""
                                INSERT INTO orders (
                                    order_no, customer_id, customer_name,
                                    phone, product_id, product_name,
                                    quantity, unit_price, total,
                                    paid, status, order_date
                                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            """, (
                                order_number(), customer_id,
                                customer_name.strip(), phone.strip(),
                                product["id"], product["name"],
                                int(quantity), unit_price, total,
                                paid, status, str(date.today())
                            ))

                            conn.execute("""
                                UPDATE products
                                SET stock = stock - ?
                                WHERE id = ?
                            """, (int(quantity), product["id"]))

                            conn.commit()

                        st.success("Order created successfully!")
                        st.rerun()

            else:
                st.warning("Please add a product in Products & Inventory first.")

    with tab2:
        all_orders = fetch_all("""
            SELECT id, order_no, customer_name, phone,
                   product_name, quantity, total, paid,
                   status, order_date
            FROM orders ORDER BY id DESC
        """)

        search = st.text_input("Search order / customer")

        if search:
            all_orders = [
                o for o in all_orders
                if search.lower() in str(o).lower()
            ]

        if all_orders:
            st.dataframe(all_orders, use_container_width=True, hide_index=True)

            st.divider()
            st.subheader("Update Order")

            order_options = {
                f"{o['order_no']} — {o['customer_name']}": o
                for o in all_orders
            }

            selected = st.selectbox(
                "Select order",
                list(order_options.keys())
            )
            current_order = order_options[selected]

            with st.form("update_order_form"):
                new_status = st.selectbox(
                    "Order Status",
                    ["Pending", "Confirmed", "Processing",
                     "Shipped", "Delivered", "Cancelled"],
                    index=[
                        "Pending", "Confirmed", "Processing",
                        "Shipped", "Delivered", "Cancelled"
                    ].index(current_order["status"])
                    if current_order["status"] in [
                        "Pending", "Confirmed", "Processing",
                        "Shipped", "Delivered", "Cancelled"
                    ] else 0
                )

                new_paid = st.number_input(
                    "Total Amount Received (₹)",
                    min_value=0.0,
                    max_value=float(current_order["total"]),
                    value=min(float(current_order["paid"]),
                              float(current_order["total"])),
                    step=10.0
                )

                update = st.form_submit_button("Save Changes")

                if update:
                    with get_db() as conn:
                        conn.execute("""
                            UPDATE orders SET status = ?, paid = ?
                            WHERE id = ?
                        """, (new_status, new_paid, current_order["id"]))
                        conn.commit()

                    st.success("Order updated.")
                    st.rerun()
        else:
            st.info("No orders found.")


# =====================================================
# CUSTOMERS
# =====================================================

elif page == "Customers":

    st.title("Customer Management")
    st.caption("Build and maintain your customer database.")

    with st.expander("＋ Add New Customer", expanded=True):
        with st.form("customer_form"):
            name = st.text_input("Full Name")
            phone = st.text_input("Phone Number")
            address = st.text_area("Address")

            submitted = st.form_submit_button("Save Customer")

            if submitted:
                if not name.strip():
                    st.error("Customer name is required.")
                else:
                    execute("""
                        INSERT INTO customers (name, phone, address)
                        VALUES (?, ?, ?)
                    """, (name.strip(), phone.strip(), address.strip()))

                    st.success("Customer added successfully.")
                    st.rerun()

    st.subheader("Customer Directory")

    customers = fetch_all("""
        SELECT c.id, c.name, c.phone, c.address,
               COUNT(o.id) AS total_orders,
               COALESCE(SUM(o.total), 0) AS lifetime_orders_value
        FROM customers c
        LEFT JOIN orders o ON c.id = o.customer_id
        GROUP BY c.id
        ORDER BY c.id DESC
    """)

    if customers:
        st.dataframe(customers, use_container_width=True, hide_index=True)
    else:
        st.info("No customers added yet.")


# =====================================================
# PRODUCTS & INVENTORY
# =====================================================

elif page == "Products & Inventory":

    st.title("Products & Inventory")
    st.caption("Manage your OBJECTRA product catalogue and stock.")

    tab1, tab2 = st.tabs(["＋ Add Product", "Inventory"])

    with tab1:
        with st.form("product_form"):
            name = st.text_input("Product Name")
            category = st.selectbox(
                "Category",
                ["Wall Art", "Framed Poster", "Wooden Clock",
                 "Decor", "Custom Product", "Other"]
            )

            col1, col2 = st.columns(2)

            with col1:
                price = st.number_input(
                    "Selling Price (₹)", min_value=0.0, step=50.0
                )

            with col2:
                cost = st.number_input(
                    "Purchase / Production Cost (₹)",
                    min_value=0.0, step=50.0
                )

            stock = st.number_input(
                "Opening Stock", min_value=0, step=1
            )

            submitted = st.form_submit_button(
                "Add Product", use_container_width=True
            )

            if submitted:
                if not name.strip():
                    st.error("Product name is required.")
                else:
                    execute("""
                        INSERT INTO products
                        (name, category, price, cost, stock)
                        VALUES (?, ?, ?, ?, ?)
                    """, (name.strip(), category, price, cost, int(stock)))

                    st.success("Product added successfully.")
                    st.rerun()

    with tab2:
        products = fetch_all(
            "SELECT * FROM products ORDER BY id DESC"
        )

        if products:
            st.dataframe(products, use_container_width=True, hide_index=True)

            st.divider()
            st.subheader("Update Product")

            product_options = {
                f"{p['name']} — Stock: {p['stock']}": p
                for p in products
            }

            selected = st.selectbox(
                "Select Product", list(product_options.keys())
            )
            product = product_options[selected]

            with st.form("update_product_form"):
                new_price = st.number_input(
                    "Selling Price",
                    min_value=0.0,
                    value=float(product["price"])
                )
                new_cost = st.number_input(
                    "Production Cost",
                    min_value=0.0,
                    value=float(product["cost"])
                )
                new_stock = st.number_input(
                    "Available Stock",
                    min_value=0,
                    value=int(product["stock"])
                )

                update = st.form_submit_button("Update Product")

                if update:
                    execute(""" 
                                       if update:
                    execute("""
                        UPDATE products
                        SET price = ?, cost = ?, stock = ?
                        WHERE id = ?
                    """, (
                        new_price,
                        new_cost,
                        int(new_stock),
                        product["id"]
                    ))

                    st.success("Product updated successfully!")
                    st.rerun()
   
