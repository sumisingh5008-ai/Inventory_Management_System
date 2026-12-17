
import streamlit as st
import mysql.connector
from datetime import date

# ---------------- PAGE CONFIGURATION ----------------
st.set_page_config(
    page_title="Inventory Management System",
    page_icon="📦",
    layout="wide"
)

# ---------------- DATABASE CONNECTION ----------------
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "1234",
    "database": "inventory_system_db"
}


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def fetch_data(query, params=None):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(query, params or ())
        return cursor.fetchall()
    finally:
        cursor.close()
        connection.close()


def execute_query(query, params=None):
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(query, params or ())
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()


def money(value):
    return f"₹ {float(value or 0):,.2f}"


def show_error(error):
    st.error(f"Something went wrong: {error}")


def get_options(query, label_column, id_column):
    rows = fetch_data(query)
    return {row[label_column]: row[id_column] for row in rows}


def go_to_page(page):
    st.session_state.page = page
    st.rerun()


# ---------------- SESSION STATE ----------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "page" not in st.session_state:
    st.session_state.page = "Dashboard"


# ---------------- LOGIN PAGE ----------------
def login_page():

    st.markdown("""
        <style>
        .block-container {
            max-width: 1500px;
            padding-top: 2rem;
            padding-left: 4rem;
            padding-right: 4rem;
        }
        </style>
    """, unsafe_allow_html=True)

    st.title("📦 Inventory Management System")
    st.header("Admin Login")
    st.write("Login to access the Inventory Management Dashboard.")

    with st.container(border=True):

        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Login", use_container_width=True):

            if username == "admin" and password == "admin123":
                st.session_state.logged_in = True
                st.session_state.page = "Dashboard"
                st.rerun()
            else:
                st.error("Invalid username or password.")


# ---------------- DASHBOARD ----------------
def dashboard_page():

    st.title("📊 Dashboard")
    st.caption("Inventory Management Overview")

    try:
        total_products = fetch_data(
            "SELECT COUNT(*) AS total FROM products"
        )[0]["total"]

        total_stock = fetch_data(
            "SELECT COALESCE(SUM(stock_quantity),0) AS total FROM products"
        )[0]["total"]

        low_stock = fetch_data("""
            SELECT COUNT(*) AS total
            FROM products
            WHERE stock_quantity <= minimum_stock
            AND product_status='Active'
        """)[0]["total"]

        total_sales = fetch_data(
            "SELECT COALESCE(SUM(total_amount),0) AS total FROM sales"
        )[0]["total"]

        total_purchases = fetch_data(
            "SELECT COALESCE(SUM(total_amount),0) AS total FROM purchases"
        )[0]["total"]

    except Exception as e:
        show_error(e)
        return

    # SUMMARY CARDS
    st.subheader("Summary Cards")

    c1, c2, c3, c4, c5 = st.columns(5)

    c1.metric("Total Products", total_products)
    c2.metric("Total Stock", total_stock)
    c3.metric("Low Stock Alerts", low_stock)
    c4.metric("Total Sales", money(total_sales))
    c5.metric("Total Purchases", money(total_purchases))

    st.divider()

    # QUICK ACTIONS
    st.subheader("⚡ Quick Actions")

    a1, a2, a3, a4 = st.columns(4)

    if a1.button("➕ Add Product", use_container_width=True):
        go_to_page("Products")

    if a2.button("🛒 New Purchase", use_container_width=True):
        go_to_page("Purchases")

    if a3.button("🧾 New Sale", use_container_width=True):
        go_to_page("Sales")

    if a4.button("📜 View Transactions", use_container_width=True):
        go_to_page("Transactions")

    st.divider()

    # PRODUCT STOCK CHART
    st.subheader("📦 Product Stock Chart")

    try:
        stock_data = fetch_data("""
            SELECT product_name, stock_quantity
            FROM products
            WHERE product_status='Active'
            ORDER BY stock_quantity DESC
            LIMIT 10
        """)

        if stock_data:
            st.bar_chart({
                row["product_name"]: int(row["stock_quantity"] or 0)
                for row in stock_data
            })
        else:
            st.info("No product data available.")

    except Exception as e:
        show_error(e)

    st.divider()

    # RECENT TRANSACTIONS
    st.subheader("📜 Recent Transactions")

    try:
        transactions = fetch_data("""
            SELECT
                st.transaction_id,
                p.product_name,
                st.transaction_type,
                st.quantity,
                st.transaction_date,
                st.remarks
            FROM stock_transactions st
            JOIN products p
            ON st.product_id = p.product_id
            ORDER BY st.transaction_date DESC,
                     st.transaction_id DESC
            LIMIT 10
        """)

        if transactions:
            st.dataframe(
                transactions,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No transactions available yet.")

    except Exception as e:
        show_error(e)


# ---------------- PRODUCTS ----------------
def products_page():

    st.title("📦 Products Management")

    tab1, tab2 = st.tabs(["Add Product", "Manage Products"])

    with tab1:

        st.subheader("Add New Product")

        try:
            categories = get_options(
                "SELECT category_id, category_name FROM categories",
                "category_name",
                "category_id"
            )

            suppliers = get_options("""
                SELECT supplier_id, supplier_name
                FROM suppliers
                WHERE supplier_status='Active'
            """, "supplier_name", "supplier_id")

        except Exception as e:
            show_error(e)
            return

        with st.form("add_product_form"):

            product_name = st.text_input("Product Name")

            category_name = st.selectbox(
                "Category",
                ["Select Category"] + list(categories.keys())
            )

            supplier_name = st.selectbox(
                "Supplier",
                ["Select Supplier"] + list(suppliers.keys())
            )

            c1, c2 = st.columns(2)

            purchase_price = c1.number_input(
                "Purchase Price", min_value=0.0
            )

            selling_price = c2.number_input(
                "Selling Price", min_value=0.0
            )

            c3, c4 = st.columns(2)

            stock_quantity = c3.number_input(
                "Opening Stock", min_value=0, step=1
            )

            minimum_stock = c4.number_input(
                "Minimum Stock", min_value=0, step=1
            )

            submitted = st.form_submit_button(
                "Add Product",
                use_container_width=True
            )

            if submitted:

                if not product_name.strip():
                    st.warning("Enter product name.")

                elif category_name == "Select Category":
                    st.warning("Select a category.")

                elif supplier_name == "Select Supplier":
                    st.warning("Select a supplier.")

                else:
                    try:
                        execute_query("""
                            INSERT INTO products
                            (
                                product_name,
                                category_id,
                                supplier_id,
                                purchase_price,
                                selling_price,
                                stock_quantity,
                                minimum_stock,
                                product_status
                            )
                            VALUES (%s,%s,%s,%s,%s,%s,%s,'Active')
                        """, (
                            product_name.strip(),
                            categories[category_name],
                            suppliers[supplier_name],
                            purchase_price,
                            selling_price,
                            stock_quantity,
                            minimum_stock
                        ))

                        st.success("Product added successfully!")
                        st.rerun()

                    except Exception as e:
                        show_error(e)

    with tab2:

        st.subheader("Manage Products")

        try:
            products = fetch_data("""
                SELECT
                    p.product_id,
                    p.product_name,
                    c.category_name,
                    s.supplier_name,
                    p.purchase_price,
                    p.selling_price,
                    p.stock_quantity,
                    p.minimum_stock,
                    p.product_status
                FROM products p
                LEFT JOIN categories c
                ON p.category_id = c.category_id
                LEFT JOIN suppliers s
                ON p.supplier_id = s.supplier_id
                ORDER BY p.product_id DESC
            """)

            st.dataframe(
                products,
                use_container_width=True,
                hide_index=True
            )

            if products:

                product_map = {
                    f'{p["product_id"]} - {p["product_name"]}':
                    p["product_id"]
                    for p in products
                }

                selected = st.selectbox(
                    "Select Product to Update or Delete",
                    list(product_map.keys())
                )

                product_id = product_map[selected]

                current = next(
                    p for p in products
                    if p["product_id"] == product_id
                )

                with st.form("update_product_form"):

                    new_name = st.text_input(
                        "Product Name",
                        value=current["product_name"] or ""
                    )

                    c1, c2 = st.columns(2)

                    new_purchase = c1.number_input(
                        "Purchase Price",
                        min_value=0.0,
                        value=float(current["purchase_price"] or 0)
                    )

                    new_selling = c2.number_input(
                        "Selling Price",
                        min_value=0.0,
                        value=float(current["selling_price"] or 0)
                    )

                    new_stock = c1.number_input(
                        "Stock Quantity",
                        min_value=0,
                        value=int(current["stock_quantity"] or 0)
                    )

                    new_minimum = c2.number_input(
                        "Minimum Stock",
                        min_value=0,
                        value=int(current["minimum_stock"] or 0)
                    )

                    statuses = ["Active", "Inactive"]

                    current_status = current["product_status"] or "Active"

                    new_status = st.selectbox(
                        "Product Status",
                        statuses,
                        index=statuses.index(current_status)
                    )

                    update_button = st.form_submit_button("Update Product")

                    if update_button:
                        try:
                            execute_query("""
                                UPDATE products
                                SET
                                    product_name=%s,
                                    purchase_price=%s,
                                    selling_price=%s,
                                    stock_quantity=%s,
                                    minimum_stock=%s,
                                    product_status=%s
                                WHERE product_id=%s
                            """, (
                                new_name,
                                new_purchase,
                                new_selling,
                                new_stock,
                                new_minimum,
                                new_status,
                                product_id
                            ))

                            st.success("Product updated successfully!")
                            st.rerun()

                        except Exception as e:
                            show_error(e)

                st.warning(
                    "A product linked to transaction records may not be deletable."
                )

                if st.button("Delete Selected Product"):
                    try:
                        execute_query(
                            "DELETE FROM products WHERE product_id=%s",
                            (product_id,)
                        )

                        st.success("Product deleted successfully!")
                        st.rerun()

                    except Exception:
                        st.error(
                            "This product has linked records and cannot be deleted."
                        )

        except Exception as e:
            show_error(e)


# ---------------- CATEGORIES ----------------
def categories_page():

    st.title("🏷️ Categories Management")

    with st.form("category_form"):

        category_name = st.text_input("Category Name")
        description = st.text_area("Description")

        submitted = st.form_submit_button("Add Category")

        if submitted:

            if not category_name.strip():
                st.warning("Enter category name.")

            else:
                try:
                    execute_query("""
                        INSERT INTO categories
                        (category_name, description)
                        VALUES (%s,%s)
                    """, (category_name.strip(), description))

                    st.success("Category added successfully!")
                    st.rerun()

                except Exception as e:
                    show_error(e)

    st.subheader("Category List")

    try:
        rows = fetch_data(
            "SELECT * FROM categories ORDER BY category_id DESC"
        )

        st.dataframe(
            rows,
            use_container_width=True,
            hide_index=True
        )

    except Exception as e:
        show_error(e)


# ---------------- SUPPLIERS ----------------
def suppliers_page():

    st.title("🚚 Suppliers Management")

    with st.form("supplier_form"):

        supplier_name = st.text_input("Supplier Name")
        contact_person = st.text_input("Contact Person")
        phone = st.text_input("Phone")
        email = st.text_input("Email")
        address = st.text_area("Address")
        city = st.text_input("City")

        submitted = st.form_submit_button("Add Supplier")

        if submitted:

            if not supplier_name.strip() or not phone.strip():
                st.warning("Supplier name and phone are required.")

            else:
                try:
                    execute_query("""
                        INSERT INTO suppliers
                        (
                            supplier_name,
                            contact_person,
                            phone,
                            email,
                            address,
                            city,
                            supplier_status
                        )
                        VALUES (%s,%s,%s,%s,%s,%s,'Active')
                    """, (
                        supplier_name,
                        contact_person,
                        phone,
                        email or None,
                        address,
                        city
                    ))

                    st.success("Supplier added successfully!")
                    st.rerun()

                except Exception as e:
                    show_error(e)

    st.subheader("Supplier List")

    try:
        rows = fetch_data(
            "SELECT * FROM suppliers ORDER BY supplier_id DESC"
        )

        st.dataframe(
            rows,
            use_container_width=True,
            hide_index=True
        )

    except Exception as e:
        show_error(e)


# ---------------- CUSTOMERS ----------------
def customers_page():

    st.title("👥 Customers Management")

    with st.form("customer_form"):

        customer_name = st.text_input("Customer Name")
        phone = st.text_input("Phone")
        email = st.text_input("Email")
        city = st.text_input("City")

        submitted = st.form_submit_button("Add Customer")

        if submitted:

            if not customer_name.strip():
                st.warning("Enter customer name.")

            else:
                try:
                    execute_query("""
                        INSERT INTO customers
                        (customer_name, phone, email, city)
                        VALUES (%s,%s,%s,%s)
                    """, (
                        customer_name,
                        phone or None,
                        email or None,
                        city
                    ))

                    st.success("Customer added successfully!")
                    st.rerun()

                except Exception as e:
                    show_error(e)

    st.subheader("Customer List")

    try:
        rows = fetch_data(
            "SELECT * FROM customers ORDER BY customer_id DESC"
        )

        st.dataframe(
            rows,
            use_container_width=True,
            hide_index=True
        )

    except Exception as e:
        show_error(e)


# ---------------- PURCHASES ----------------
def purchases_page():

    st.title("🛒 Purchases")

    try:
        suppliers = get_options("""
            SELECT supplier_id, supplier_name
            FROM suppliers
            WHERE supplier_status='Active'
        """, "supplier_name", "supplier_id")

        products = get_options("""
            SELECT product_id, product_name
            FROM products
            WHERE product_status='Active'
        """, "product_name", "product_id")

    except Exception as e:
        show_error(e)
        return

    if not suppliers or not products:
        st.warning(
            "Add at least one active supplier and product first."
        )
        return

    with st.form("purchase_form"):

        supplier_name = st.selectbox(
            "Select Supplier",
            list(suppliers.keys())
        )

        product_name = st.selectbox(
            "Select Product",
            list(products.keys())
        )

        quantity = st.number_input(
            "Purchase Quantity",
            min_value=1,
            step=1
        )

        product_id = products[product_name]

        product_info = fetch_data(
            "SELECT purchase_price FROM products WHERE product_id=%s",
            (product_id,)
        )

        price = float(product_info[0]["purchase_price"] or 0)

        st.write("Purchase Price:", money(price))
        st.write("Total Amount:", money(price * quantity))

        payment_status = st.selectbox(
            "Payment Status",
            ["Paid", "Pending"]
        )

        submitted = st.form_submit_button(
            "Save Purchase",
            use_container_width=True
        )

        if submitted:

            connection = get_connection()
            cursor = connection.cursor()

            try:
                cursor.execute("""
                    INSERT INTO purchases
                    (
                        supplier_id,
                        total_amount,
                        purchase_date,
                        payment_status
                    )
                    VALUES (%s,%s,%s,%s)
                """, (
                    suppliers[supplier_name],
                    price * quantity,
                    date.today(),
                    payment_status
                ))

                cursor.execute("""
                    UPDATE products
                    SET stock_quantity = stock_quantity + %s
                    WHERE product_id=%s
                """, (quantity, product_id))

                cursor.execute("""
                    INSERT INTO stock_transactions
                    (
                        product_id,
                        transaction_type,
                        quantity,
                        transaction_date,
                        remarks
                    )
                    VALUES (%s,'Purchase',%s,NOW(),%s)
                """, (
                    product_id,
                    quantity,
                    "Purchase from " + supplier_name
                ))

                connection.commit()

                st.success("Purchase recorded and stock updated!")
                st.rerun()

            except Exception as e:
                connection.rollback()
                show_error(e)

            finally:
                cursor.close()
                connection.close()

    st.divider()
    st.subheader("Purchase History")

    try:
        rows = fetch_data("""
            SELECT
                p.purchase_id,
                s.supplier_name,
                p.total_amount,
                p.purchase_date,
                p.payment_status
            FROM purchases p
            LEFT JOIN suppliers s
            ON p.supplier_id = s.supplier_id
            ORDER BY p.purchase_id DESC
        """)

        st.dataframe(
            rows,
            use_container_width=True,
            hide_index=True
        )

    except Exception as e:
        show_error(e)


# ---------------- SALES ----------------
def sales_page():

    st.title("🧾 Sales")

    try:
        customers = get_options(
            "SELECT customer_id, customer_name FROM customers",
            "customer_name",
            "customer_id"
        )

        products = get_options("""
            SELECT product_id, product_name
            FROM products
            WHERE product_status='Active'
        """, "product_name", "product_id")

    except Exception as e:
        show_error(e)
        return

    if not products:
        st.warning("Add an active product first.")
        return

    if not customers:
        st.warning("Add a customer before recording a sale.")
        return

    with st.form("sales_form"):

        customer_name = st.selectbox(
            "Select Customer",
            list(customers.keys())
        )

        product_name = st.selectbox(
            "Select Product",
            list(products.keys())
        )

        product_id = products[product_name]

        product_info = fetch_data("""
            SELECT selling_price, stock_quantity
            FROM products
            WHERE product_id=%s
        """, (product_id,))[0]

        selling_price = float(product_info["selling_price"] or 0)
        available_stock = int(product_info["stock_quantity"] or 0)

        st.write("Selling Price:", money(selling_price))
        st.write("Available Stock:", available_stock)

        quantity = st.number_input(
            "Sale Quantity",
            min_value=1,
            step=1
        )

        payment_method = st.selectbox(
            "Payment Method",
            ["Cash", "UPI", "Card", "Bank Transfer"]
        )

        st.write("Total Amount:", money(selling_price * quantity))

        submitted = st.form_submit_button(
            "Complete Sale",
            use_container_width=True
        )

        if submitted:

            if quantity > available_stock:
                st.error("Not enough stock available.")

            else:
                connection = get_connection()
                cursor = connection.cursor()

                try:
                    cursor.execute("""
                        INSERT INTO sales
                        (
                            customer_id,
                            total_amount,
                            sale_date,
                            payment_method
                        )
                        VALUES (%s,%s,%s,%s)
                    """, (
                        customers[customer_name],
                        selling_price * quantity,
                        date.today(),
                        payment_method
                    ))

                    cursor.execute("""
                        UPDATE products
                        SET stock_quantity = stock_quantity - %s
                        WHERE product_id=%s
                        AND stock_quantity >= %s
                    """, (quantity, product_id, quantity))

                    if cursor.rowcount != 1:
                        raise Exception("Stock is insufficient.")

                    cursor.execute("""
                        INSERT INTO stock_transactions
                        (
                            product_id,
                            transaction_type,
                            quantity,
                            transaction_date,
                            remarks
                        )
                        VALUES (%s,'Sale',%s,NOW(),%s)
                    """, (
                        product_id,
                        quantity,
                        "Sale to " + customer_name
                    ))

                    connection.commit()

                    st.success("Sale completed and stock updated!")
                    st.rerun()

                except Exception as e:
                    connection.rollback()
                    show_error(e)

                finally:
                    cursor.close()
                    connection.close()

    st.divider()
    st.subheader("Sales History")

    try:
        rows = fetch_data("""
            SELECT
                s.sale_id,
                c.customer_name,
                s.total_amount,
                s.sale_date,
                s.payment_method
            FROM sales s
            LEFT JOIN customers c
            ON s.customer_id = c.customer_id
            ORDER BY s.sale_id DESC
        """)

        st.dataframe(
            rows,
            use_container_width=True,
            hide_index=True
        )

    except Exception as e:
        show_error(e)


# ---------------- TRANSACTIONS ----------------
def transactions_page():

    st.title("📜 Transactions")
    st.caption("Purchase, sale and stock adjustment history")

    transaction_type = st.selectbox(
        "Filter Transaction Type",
        ["All", "Purchase", "Sale", "Adjustment"]
    )

    try:
        base_query = """
            SELECT
                st.transaction_id,
                p.product_name,
                st.transaction_type,
                st.quantity,
                st.transaction_date,
                st.remarks
            FROM stock_transactions st
            JOIN products p
            ON st.product_id = p.product_id
        """

        if transaction_type == "All":

            rows = fetch_data(
                base_query +
                """ ORDER BY st.transaction_date DESC,
                    st.transaction_id DESC"""
            )

        else:

            rows = fetch_data(
                base_query +
                """ WHERE st.transaction_type=%s
                    ORDER BY st.transaction_date DESC,
                    st.transaction_id DESC""",
                (transaction_type,)
            )

        if rows:
            st.dataframe(
                rows,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No transactions found.")

    except Exception as e:
        show_error(e)

    st.divider()
    st.subheader("Stock Adjustment")

    try:
        products = get_options("""
            SELECT product_id, product_name
            FROM products
            WHERE product_status='Active'
        """, "product_name", "product_id")

    except Exception as e:
        show_error(e)
        return

    if not products:
        st.info("Add a product before making stock adjustments.")
        return

    with st.form("adjustment_form"):

        product_name = st.selectbox(
            "Select Product",
            list(products.keys())
        )

        adjustment_type = st.selectbox(
            "Adjustment Type",
            ["Add Stock", "Reduce Stock"]
        )

        quantity = st.number_input(
            "Quantity",
            min_value=1,
            step=1
        )

        remarks = st.text_input("Remarks")

        submitted = st.form_submit_button("Save Adjustment")

        if submitted:

            product_id = products[product_name]

            change = (
                quantity
                if adjustment_type == "Add Stock"
                else -quantity
            )

            connection = get_connection()
            cursor = connection.cursor()

            try:
                cursor.execute("""
                    UPDATE products
                    SET stock_quantity = stock_quantity + %s
                    WHERE product_id=%s
                    AND stock_quantity + %s >= 0
                """, (change, product_id, change))

                if cursor.rowcount != 1:
                    raise Exception("Insufficient stock for reduction.")

                cursor.execute("""
                    INSERT INTO stock_transactions
                    (
                        product_id,
                        transaction_type,
                        quantity,
                        transaction_date,
                        remarks
                    )
                    VALUES (%s,'Adjustment',%s,NOW(),%s)
                """, (
                    product_id,
                    quantity,
                    remarks or adjustment_type
                ))

                connection.commit()

                st.success("Stock adjustment saved!")
                st.rerun()

            except Exception as e:
                connection.rollback()
                show_error(e)

            finally:
                cursor.close()
                connection.close()


# ---------------- REPORTS ----------------
def reports_page():

    st.title("📈 Reports")

    try:
        total_sales = fetch_data(
            "SELECT COALESCE(SUM(total_amount),0) AS total FROM sales"
        )[0]["total"]

        total_purchases = fetch_data(
            "SELECT COALESCE(SUM(total_amount),0) AS total FROM purchases"
        )[0]["total"]

        c1, c2 = st.columns(2)

        c1.metric("Total Sales", money(total_sales))
        c2.metric("Total Purchases", money(total_purchases))

        st.divider()
        st.subheader("Low Stock Products")

        low_stock = fetch_data("""
            SELECT
                product_id,
                product_name,
                stock_quantity,
                minimum_stock
            FROM products
            WHERE stock_quantity <= minimum_stock
            AND product_status='Active'
            ORDER BY stock_quantity ASC
        """)

        if low_stock:
            st.dataframe(
                low_stock,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.success("No low-stock products.")

        st.divider()
        st.subheader("Product Stock Report")

        stock_report = fetch_data("""
            SELECT
                product_id,
                product_name,
                stock_quantity,
                minimum_stock,
                product_status
            FROM products
            ORDER BY product_name
        """)

        st.dataframe(
            stock_report,
            use_container_width=True,
            hide_index=True
        )

    except Exception as e:
        show_error(e)


# ---------------- MAIN APPLICATION ----------------
def main():

    if not st.session_state.logged_in:
        login_page()
        return

    st.sidebar.title("📦 Inventory System")
    st.sidebar.caption("Admin Panel")

    pages = [
        "Dashboard",
        "Products",
        "Categories",
        "Suppliers",
        "Customers",
        "Purchases",
        "Sales",
        "Transactions",
        "Reports"
    ]

    selected_page = st.sidebar.radio(
        "",
        pages,
        index=pages.index(st.session_state.page)
        if st.session_state.page in pages else 0
    )

    st.session_state.page = selected_page

    if st.sidebar.button("Logout", use_container_width=True):

        st.session_state.logged_in = False
        st.session_state.page = "Dashboard"
        st.rerun()

    if selected_page == "Dashboard":
        dashboard_page()

    elif selected_page == "Products":
        products_page()

    elif selected_page == "Categories":
        categories_page()

    elif selected_page == "Suppliers":
        suppliers_page()

    elif selected_page == "Customers":
        customers_page()

    elif selected_page == "Purchases":
        purchases_page()

    elif selected_page == "Sales":
        sales_page()

    elif selected_page == "Transactions":
        transactions_page()

    elif selected_page == "Reports":
        reports_page()


main()
