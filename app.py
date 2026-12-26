from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)

app.secret_key = "finance_tracker_secret"


# Database connection
def get_db():
    conn = sqlite3.connect("finance.db")
    conn.row_factory = sqlite3.Row
    return conn


# Users table create
def create_table():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        type TEXT NOT NULL,
        amount REAL NOT NULL,
        category TEXT,
        date TEXT NOT NULL
        )
""")

    conn.commit()
    conn.close()


# --- REGISTER ---

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")

        print("EMAIL RECEIVED:", email)

        conn = get_db()

        try:
            conn.execute(
                """INSERT INTO users (name, email, password)
                VALUES (?, ?, ?)""",
                (name, email, password)
            )

            conn.commit()
            conn.close()

            print("Registion successful")
            return redirect("/login")

        except sqlite3.IntegrityError as e:
            conn.close()
            print("DATABASE ERROR:" ,e)
            return "DATABASE ERROR:" + str(e)

    return render_template("register.html")


# --- LOGIN ---

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email")
        password = request.form.get("password")

        print("LOGIN EMAIL:", email)
        print("LOGIN PASSWORD:" ,password)

        conn = get_db()

        user = conn.execute(
            """
            SELECT * FROM users
            WHERE email = ? AND password = ?
            """,
            (email, password)
        ).fetchone()

        conn.close()

        print ("USER FOUND:" , user)

        if user:

            # Session create
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]

            # Dashboard par bhejo
            return redirect("/dashboard")

        return "Invalid email or password"

    return render_template("login.html")


# --- DASHBOARD ---
@app.route("/dashboard")
def dashboard():

    # Agar login nahi hai
    if "user_id" not in session:
        return redirect("/login")

    conn = get_db()

    # Total Income
    income_result = conn.execute("""
        SELECT COALESCE(SUM(amount), 0)
        FROM transactions
        WHERE user_id = ? AND type = 'income'
    """, (session["user_id"],)).fetchone()

    # Total Expense
    expense_result = conn.execute("""
        SELECT COALESCE(SUM(amount), 0)
        FROM transactions
        WHERE user_id = ? AND type = 'expense'
    """, (session["user_id"],)).fetchone()

    conn.close()

    total_income = income_result[0]
    total_expense = expense_result[0]

    # Balance
    balance = total_income - total_expense

    return render_template(
        "dashboard.html",
        name=session["user_name"],
        total_income=total_income,
        total_expense=total_expense,
        balance=balance
    )

@app.route("/transaction")
def transaction():

    if "user_id" not in session:
        return redirect("/login")

    conn = get_db()

    transactions = conn.execute("""
        SELECT *
        FROM transactions
        WHERE user_id = ?
        ORDER BY date DESC, id DESC
    """, (session["user_id"],)).fetchall()

    conn.close()

    return render_template(
        "transaction.html",
        transactions=transactions
    )

@app.route("/income", methods=["GET", "POST"])
def income():

    if "user_id" not in session:
        return redirect("/login")

    if request.method == "POST":

        amount = request.form.get("amount")
        category = request.form.get("category")
        date = request.form.get("date")

        conn = get_db()

        conn.execute("""
            INSERT INTO transactions
            (user_id, type, amount, category, date)
            VALUES (?, ?, ?, ?, ?)
        """, (
            session["user_id"],
            "income",
            amount,
            category,
            date
        ))

        conn.commit()
        conn.close()

        return redirect("/dashboard")

    return render_template("income.html")

@app.route("/expense", methods=["GET", "POST"])
def expense():

    if "user_id" not in session:
        return redirect("/login")

    if request.method == "POST":

        amount = request.form.get("amount")
        category = request.form.get("category")
        date = request.form.get("date")

        conn = get_db()

        conn.execute("""
            INSERT INTO transactions
            (user_id, type, amount, category, date)
            VALUES (?, ?, ?, ?, ?)
        """, (
            session["user_id"],
            "expense",
            amount,
            category,
            date
        ))

        conn.commit()
        conn.close()

        return redirect("/dashboard")

    return render_template("expense.html")

@app.route("/delete_transaction/<int:id>",methods = ["POST"])

def delete_transaction(id):
    if "user_id" not in session:
        return redirect("/login")
    conn = sqlite3.connect("finance.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM transactions WHERE id = ? AND user_id = ?",(id,session["user_id"])
    )

    conn.commit()
    conn.close()

    return"", 200

# --- REPORT ---

@app.route("/report")
def report():

    if "user_id" not in session:
        return redirect("/login")

    conn = get_db()

    # Total Income
    income_result = conn.execute("""
        SELECT COALESCE(SUM(amount), 0)
        FROM transactions
        WHERE user_id = ? AND type = 'income'
    """, (session["user_id"],)).fetchone()

    # Total Expense
    expense_result = conn.execute("""
        SELECT COALESCE(SUM(amount), 0)
        FROM transactions
        WHERE user_id = ? AND type = 'expense'
    """, (session["user_id"],)).fetchone()

    # Monthly Report
    monthly_result = conn.execute("""
        SELECT
            strftime('%Y-%m', date) AS month,
            SUM(CASE WHEN type = 'income' THEN amount ELSE 0 END) AS income,
            SUM(CASE WHEN type = 'expense' THEN amount ELSE 0 END) AS expense
        FROM transactions
        WHERE user_id = ?
        GROUP BY strftime('%Y-%m', date)
        ORDER BY month DESC
    """, (session["user_id"],)).fetchall()

    category_result = conn.execute("""
SELECT category, SUM(amount) AS total FROM transactions
WHERE user_id = ? AND type = 'expense'
GROUP BY category
ORDER BY total DESC
""", (session["user_id"],)).fetchall()

    conn.close()

    total_income = income_result[0]
    total_expense = expense_result[0]

    # Total Saving / Balance
    balance = total_income - total_expense

    return render_template(
        "report.html",
        total_income=total_income,
        total_expense=total_expense,
        balance=balance,
        monthly_result=monthly_result,
        category_result=category_result
    )

@app.route("/")
def home():
    return render_template("/index.html")

@app.route("/index")
def index():
    return render_template("index.html")

@app.route("/logout")

def logout():
    session.clear()
    return redirect("/index")
# ---- RUN APP ---

create_table()

if __name__ == "__main__":
    app.run(debug=True)
