import streamlit as st
import sqlite3
from datetime import date, datetime
from pathlib import Path

# =====================================================
# OBJECTRA OMS | BUSINESS MANAGEMENT SYSTEM
# Modern UI | Existing SQLite data preserved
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
            order_source TEXT NOT NULL DEFAULT 'Other',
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
        # Add the channel column only if an older database does not have it.
        cols = [r[1] for r in conn.execute("PRAGMA table_info(orders)").fetchall()]
        if "order_source" not in cols:
            conn.execute("ALTER TABLE orders ADD COLUMN order_source TEXT NOT NULL DEFAULT 'Other'")
        conn.commit()


init_db()

# ---------------- HELPERS ----------------
def fetch_all(query, params=()):
    with get_db() as conn:
        return [dict(r) for r in conn.execute(query, params).fetchall()]


def execute(query, params=()):
    with get_db() as conn:
        cur = conn.execute(query, params)
        conn.commit()
        return cur.lastrowid


def money(value):
    return f"₹{float(value or 0):,.2f}"


def order_number():
    return "OBJ-" + datetime.now().strftime("%y%m%d%H%M%S%f")


def get_stats():
    with get_db() as conn:
        orders = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
        received = conn.execute("SELECT COALESCE(SUM(paid),0) FROM orders").fetchone()[0]
        due = conn.execute("SELECT COALESCE(SUM(total-paid),0) FROM orders").fetchone()[0]
        expenses = conn.execute("SELECT COALESCE(SUM(amount),0) FROM expenses").fetchone()[0]
        products = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
        low = conn.execute("SELECT COUNT(*) FROM products WHERE stock <= 5").fetchone()[0]
    return orders, received, due, expenses, products, low

# ---------------- MODERN DESIGN ----------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');
:root { --ink:#171923; --muted:#747887; --line:#e9eaf0; --paper:#f5f6fa; --accent:#635bdb; }
html, body, [class*="css"] { font-family:'DM Sans', sans-serif; }
.stApp { background:var(--paper); color:var(--ink); }
.block-container { padding-top:1.6rem; padding-bottom:2.5rem; max-width:1400px; }
[data-testid="stSidebar"] { background:#171923; border-right:1px solid #292b38; }
[data-testid="stSidebar"] * { color:#f5f5f8 !important; }
[data-testid="stSidebar"] [data-testid="stRadio"] label { padding:9px 12px; border-radius:10px; }
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover { background:#292b3a; }
.brand-mark { font-size:27px; font-weight:800; letter-spacing:5px; color:white; margin:8px 0 0; }
.brand-sub { color:#a5a7b4; font-size:10px; letter-spacing:2.4px; margin:0 0 22px; }
.topline { color:var(--muted); font-size:12px; letter-spacing:1.5px; font-weight:700; text-transform:uppercase; }
.hero-title { font-size:30px; line-height:1.15; font-weight:800; letter-spacing:-1px; margin:5px 0 4px; color:var(--ink); }
.hero-sub { color:var(--muted); margin-bottom:22px; }
.metric-card { background:#fff; border:1px solid var(--line); border-radius:16px; padding:18px 19px; min-height:116px; box-shadow:0 3px 14px rgba(20,25,50,.035); }
.metric-label { color:var(--muted); font-size:11px; font-weight:700; letter-spacing:1.1px; text-transform:uppercase; }
.metric-value { color:var(--ink); font-size:25px; font-weight:800; margin-top:12px; letter-spacing:-.5px; }
.panel { background:#fff; border:1px solid var(--line); border-radius:16px; padding:18px; }
.section-heading { font-size:19px; font-weight:800; margin:18px 0 10px; }
div.stButton > button, div.stFormSubmitButton > button { border-radius:10px; min-height:42px; font-weight:700; border:1px solid #222433; background:#222433; color:white; }
div.stButton > button:hover, div.stFormSubmitButton > button:hover { background:var(--accent); border-color:var(--accent); color:white; }
[data-testid="stMetric"] { background:white; border:1px solid var(--line); padding:15px; border-radius:14px; }
[data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:12px; overflow:hidden; }
.stTabs [data-baseweb="tab-list"] { gap:8px; }
.stTabs [data-baseweb="tab"] { border-radius:9px; padding:9px 15px; }
input, textarea, [data-baseweb="select"] { border-radius:9px !important; }
hr { border-color:var(--line); }
@media (max-width: 700px) { .hero-title{font-size:25px;} .metric-value{font-size:21px;} .block-container{padding-left:1rem;padding-right:1rem;} }
</style>
""", unsafe_allow_html=True)

# ---------------- NAVIGATION ----------------
with st.sidebar:
    st.markdown('<div class="brand-mark">OBJECTRA</div><div class="brand-sub">BUSINESS OPERATING SYSTEM</div>', unsafe_allow_html=True)
    st.divider()
    page = st.radio(
        "MAIN MENU",
        ["Home", "Orders", "Customers", "Products", "Finance"],
        label_visibility="visible"
    )
    st.divider()
    st.caption("OBJECTRA OMS  •  VERSION 1.1")
    st.caption("Your business. Under control.")

st.markdown(f'<div class="topline">OBJECTRA  /  {page.upper()}</div>', unsafe_allow_html=True)
st.markdown(f'<div class="hero-title">{page}</div>', unsafe_allow_html=True)
st.markdown(f'<div class="hero-sub">{date.today().strftime("%A, %d %B %Y")} · Manage your business in one place.</div>', unsafe_allow_html=True)

# =====================================================
# HOME
# =====================================================
if page == "Home":
    total_orders, received, due, expenses, products_count, low_stock = get_stats()
    st.markdown("<div class='section-heading'>Business at a glance</div>", unsafe_allow_html=True)
    cards = [
        ("TOTAL ORDERS", str(total_orders)),
        ("MONEY RECEIVED", money(received)),
        ("PAYMENTS DUE", money(due)),
        ("TOTAL EXPENSES", money(expenses)),
    ]
    cols = st.columns(4)
    for col, (label, value) in zip(cols, cards):
        with col:
            st.markdown(f"<div class='metric-card'><div class='metric-label'>{label}</div><div class='metric-value'>{value}</div></div>", unsafe_allow_html=True)
    st.markdown("<div class='section-heading'>Quick overview</div>", unsafe_allow_html=True)
    a, b, c = st.columns(3)
    a.metric("Products in catalogue", products_count)
    b.metric("Low stock products", low_stock)
    b.caption("Low stock means 5 units or fewer.")
    c.metric("Outstanding payments", money(due))
    left, right = st.columns([1.5, 1])
    with left:
        st.markdown("<div class='section-heading'>Recent orders</div>", unsafe_allow_html=True)
        recent = fetch_all("""SELECT order_no AS 'Order ID', customer_name AS 'Customer', product_name AS 'Product', total AS 'Total (₹)', paid AS 'Paid (₹)', status AS 'Status', order_date AS 'Date' FROM orders ORDER BY id DESC LIMIT 8""")
        if recent:
            st.dataframe(recent, use_container_width=True, hide_index=True)
        else:
            st.info("No orders yet. Create your first order from Orders.")
    with right:
        st.markdown("<div class='section-heading'>Low stock watch</div>", unsafe_allow_html=True)
        low_items = fetch_all("SELECT name AS Product, stock AS Available FROM products WHERE stock <= 5 ORDER BY stock ASC LIMIT 8")
        if low_items:
            st.dataframe(low_items, use_container_width=True, hide_index=True)
        else:
            st.success("All products have comfortable stock levels.")

# =====================================================
# ORDERS
# =====================================================
elif page == "Orders":
    st.caption("Create orders, track delivery status and update payments.")
    new_tab, all_tab = st.tabs(["＋ Create order", "All orders"])
    with new_tab:
        products_list = fetch_all("SELECT * FROM products ORDER BY name")
        customers_list = fetch_all("SELECT * FROM customers ORDER BY name")
        if not products_list:
            st.warning("First add a product in Products so it can be selected in an order.")
        else:
            with st.form("new_order_form"):
                st.markdown("#### Customer details")
                customer_mode = st.radio("Customer type", ["Existing customer", "New customer"], horizontal=True)
                customer_id = None
                if customer_mode == "Existing customer":
                    if customers_list:
                        customer_map = {f"{c['name']} · {c['phone'] or 'No phone'}": c for c in customers_list}
                        selected = st.selectbox("Choose customer", list(customer_map.keys()))
                        customer = customer_map[selected]
                        customer_name, phone = customer["name"], customer["phone"] or ""
                        customer_id = customer["id"]
                    else:
                        st.warning("No saved customers. Choose New customer.")
                        customer_name, phone = "", ""
                else:
                    customer_name = st.text_input("Customer name")
                    phone = st.text_input("Phone number")
                st.markdown("#### Product & payment")
                product_map = {f"{p['name']} · {money(p['price'])} · Stock {p['stock']}": p for p in products_list}
                selected_product = st.selectbox("Choose product", list(product_map.keys()))
                product = product_map[selected_product]
                c1, c2 = st.columns(2)
                with c1:
                    quantity = st.number_input("Quantity", min_value=1, value=1, step=1)
                with c2:
                    unit_price = st.number_input("Selling price (₹)", min_value=0.0, value=float(product["price"]), step=10.0)
                total = int(quantity) * float(unit_price)
                st.info(f"Order total: **{money(total)}**")
                c3, c4 = st.columns(2)
                with c3:
                    paid = st.number_input("Amount received (₹)", min_value=0.0, max_value=float(total), value=0.0, step=10.0)
                with c4:
                    status = st.selectbox("Order status", ["Pending", "Confirmed", "Processing", "Shipped", "Delivered", "Cancelled"])
                order_source = st.selectbox("Order received from", ["WhatsApp", "Instagram", "Other"])
                submitted = st.form_submit_button("Create order", use_container_width=True)
                if submitted:
                    if not customer_name.strip():
                        st.error("Customer name is required.")
                    elif int(quantity) > int(product["stock"]):
                        st.error(f"Not enough stock. Available: {product['stock']}.")
                    else:
                        with get_db() as conn:
                            if customer_mode == "New customer":
                                conn.execute("INSERT INTO customers (name, phone) VALUES (?, ?)", (customer_name.strip(), phone.strip()))
                                customer_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
                            conn.execute("""INSERT INTO orders (order_no, customer_id, customer_name, phone, product_id, product_name, quantity, unit_price, total, paid, status, order_source, order_date) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""", (order_number(), customer_id, customer_name.strip(), phone.strip(), product["id"], product["name"], int(quantity), unit_price, total, paid, status, order_source, str(date.today())))
                            conn.execute("UPDATE products SET stock = stock - ? WHERE id = ?", (int(quantity), product["id"]))
                            conn.commit()
                        st.success("Order created and customer linked successfully.")
                        st.rerun()
    with all_tab:
        orders = fetch_all("""SELECT id, order_no AS 'Order ID', customer_name AS 'Customer', phone AS 'Phone', product_name AS 'Product', quantity AS 'Qty', total AS 'Total (₹)', paid AS 'Paid (₹)', status AS 'Status', order_source AS 'Channel', order_date AS 'Date' FROM orders ORDER BY id DESC""")
        query = st.text_input("Search by order ID, customer or phone", key="order_search")
        if query:
            orders = [o for o in orders if query.lower() in str(o).lower()]
        if orders:
            st.dataframe(orders, use_container_width=True, hide_index=True)
            st.markdown("#### Update an order")
            raw_orders = fetch_all("SELECT * FROM orders ORDER BY id DESC")
            options = {f"{o['order_no']} · {o['customer_name']}": o for o in raw_orders}
            chosen = st.selectbox("Select order", list(options.keys()), key="update_order_select")
            current = options[chosen]
            with st.form("update_order_form"):
                statuses = ["Pending", "Confirmed", "Processing", "Shipped", "Delivered", "Cancelled"]
                new_status = st.selectbox("Status", statuses, index=statuses.index(current["status"]) if current["status"] in statuses else 0)
                new_paid = st.number_input("Total payment received (₹)", min_value=0.0, max_value=float(current["total"]), value=min(float(current["paid"]), float(current["total"])), step=10.0)
                save = st.form_submit_button("Save order changes")
                if save:
                    with get_db() as conn:
                        conn.execute("UPDATE orders SET status = ?, paid = ? WHERE id = ?", (new_status, new_paid, current["id"]))
                        conn.commit()
                    st.success("Order updated.")
                    st.rerun()
        else:
            st.info("No matching orders found.")

# =====================================================
# CUSTOMERS
# =====================================================
elif page == "Customers":
    st.caption("Keep customer contact details and purchase history together.")
    add_tab, directory_tab = st.tabs(["＋ Add customer", "Customer directory"])
    with add_tab:
        with st.form("customer_form", clear_on_submit=True):
            name = st.text_input("Full name")
            phone = st.text_input("Phone number")
            address = st.text_area("Address")
            save = st.form_submit_button("Save customer", use_container_width=True)
            if save:
                if not name.strip():
                    st.error("Customer name is required.")
                else:
                    execute("INSERT INTO customers (name, phone, address) VALUES (?, ?, ?)", (name.strip(), phone.strip(), address.strip()))
                    st.success("Customer saved.")
                    st.rerun()
    with directory_tab:
        customers = fetch_all("""SELECT c.id AS 'ID', c.name AS 'Customer', c.phone AS 'Phone', c.address AS 'Address', COUNT(o.id) AS 'Orders', COALESCE(SUM(o.total),0) AS 'Order value (₹)', COALESCE(SUM(o.paid),0) AS 'Paid (₹)', COALESCE(SUM(o.total-o.paid),0) AS 'Due (₹)' FROM customers c LEFT JOIN orders o ON c.id=o.customer_id GROUP BY c.id ORDER BY c.id DESC""")
        q = st.text_input("Search customer by name or phone", key="customer_search")
        if q:
            customers = [c for c in customers if q.lower() in str(c).lower()]
        if customers:
            st.dataframe(customers, use_container_width=True, hide_index=True)
            st.markdown("#### Customer order history")
            raw_customers = fetch_all("SELECT id, name, phone FROM customers ORDER BY name")
            cmap = {f"{c['name']} · {c['phone'] or 'No phone'}": c for c in raw_customers}
            if cmap:
                who = st.selectbox("Choose customer", list(cmap.keys()))
                cid = cmap[who]["id"]
                history = fetch_all("SELECT order_no AS 'Order ID', product_name AS 'Product', quantity AS 'Qty', total AS 'Total (₹)', paid AS 'Paid (₹)', status AS 'Status', order_date AS 'Date' FROM orders WHERE customer_id=? ORDER BY id DESC", (cid,))
                if history:
                    st.dataframe(history, use_container_width=True, hide_index=True)
                else:
                    st.info("No orders linked to this customer yet.")
        else:
            st.info("No customers found. Add your first customer.")

# =====================================================
# PRODUCTS
# =====================================================
elif page == "Products":
    st.caption("Manage your catalogue, selling prices, costs and available stock.")
    add_tab, stock_tab = st.tabs(["＋ Add product", "Stock & products"])
    with add_tab:
        with st.form("product_form", clear_on_submit=True):
            name = st.text_input("Product name")
            category = st.selectbox("Category", ["Wall Art", "Framed Poster", "Wooden Clock", "Decor", "Custom Product", "Other"])
            c1, c2 = st.columns(2)
            with c1:
                price = st.number_input("Selling price (₹)", min_value=0.0, step=50.0)
            with c2:
                cost = st.number_input("Purchase / production cost (₹)", min_value=0.0, step=50.0)
            stock = st.number_input("Opening stock", min_value=0, step=1)
            save = st.form_submit_button("Add product", use_container_width=True)
            if save:
                if not name.strip():
                    st.error("Product name is required.")
                else:
                    execute("INSERT INTO products (name, category, price, cost, stock) VALUES (?, ?, ?, ?, ?)", (name.strip(), category, price, cost, int(stock)))
                    st.success("Product added.")
                    st.rerun()
    with stock_tab:
        products = fetch_all("SELECT id AS 'ID', name AS 'Product', category AS 'Category', price AS 'Price (₹)', cost AS 'Cost (₹)', stock AS 'Stock' FROM products ORDER BY id DESC")
        if products:
            st.dataframe(products, use_container_width=True, hide_index=True)
            raw = fetch_all("SELECT id, name, stock FROM products ORDER BY name")
