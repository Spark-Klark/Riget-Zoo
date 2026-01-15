from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3, os
app = Flask(__name__)
app.secret_key = "supersecret"
# --- Create Database ---
def init_db():
    if not os.path.exists("booking.db"):
        conn = sqlite3.connect("booking.db")
        c = conn.cursor()
        # Users table
        c.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
        """)

        # Ticket types table
        c.execute("""
        CREATE TABLE IF NOT EXISTS ticket_types(
            ticket_id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT NOT NULL,
            cost INTEGER NOT NULL
        )
        """)

        # Bookings table
        c.execute("""
        CREATE TABLE IF NOT EXISTS bookings(
            booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            ticket_id INTEGER NOT NULL,
            people INTEGER NOT NULL,
            date TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (ticket_id) REFERENCES ticket_types(ticket_id)
        )
        """)


    # Education
    
        c.execute("""
        CREATE TABLE IF NOT EXISTS education (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            summary TEXT NOT NULL,
            image TEXT NOT NULL,
            content TEXT NOT NULL
        );
        """)


        c.execute("INSERT INTO ticket_types (type, cost) VALUES ('Adult', 30)")
        c.execute("INSERT INTO ticket_types (type, cost) VALUES ('Child', 20)")
        c.execute("INSERT INTO ticket_types (type, cost) VALUES ('Student', 20)")


        conn.commit()
        conn.close()
init_db()

def get_db():
    return sqlite3.connect("booking.db", check_same_thread=False)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        db = get_db()
        c = db.cursor()
        # Insert new user
        try:
            c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
            db.commit()
        except:
            return "User already exists"
        return redirect("/login")
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        db = get_db()
        c = db.cursor()
        c.execute("SELECT id FROM users WHERE username=? AND password=?", (username, password))
        user = c.fetchone()
        if user:
            session["user_id"] = user[0]
            session["username"] = username
            return redirect("/")
        else:
            return render_template("login.html", message = "Invalid Login")
    return render_template("login.html")

@app.route("/", methods=["GET", "POST"])
@app.route("/booking", methods=["GET", "POST"])
def booking():
    # must be logged in
    if "user_id" not in session:
        return redirect("/login")
    if request.method == "POST":
        selected_date = request.form["date"]
        adults = int(request.form["adults"])
        children = int(request.form["children"])
        students = int(request.form["students"])

        db = get_db()
        c = db.cursor()

        adultCost = c.execute("""
                        SELECT cost FROM ticket_types WHERE ticket_id = 1
                            """).fetchone()[0]
        
        totalAdultCost = 0

        childCost = c.execute("""
                        SELECT cost FROM ticket_types WHERE ticket_id = 2
                            """).fetchone()[0]
        
        totalChildCost = 0

        studentCost = c.execute("""
                        SELECT cost FROM ticket_types WHERE ticket_id = 3
                            """).fetchone()[0]
        
        totalStudentCost = 0

        if adults > 0:
            totalAdultCost = adults * adultCost
            c.execute("""
                INSERT INTO bookings (user_id, ticket_id, people, date)
                VALUES (?, ?, ?, ?)
            """, (session["user_id"], 1, adults, selected_date))  # 1 = Adults

        if children > 0:
            totalChildCost = children * childCost
            c.execute("""
                INSERT INTO bookings (user_id, ticket_id, people, date)
                VALUES (?, ?, ?, ?)
            """, (session["user_id"], 2, children, selected_date))  # 2 = Children

        if students > 0:
            totalStudentCost = students * studentCost
            c.execute("INSERT INTO bookings (user_id, ticket_id, people, date) VALUES (?, ?, ?, ?)", (session["user_id"], 3, students, selected_date))
        
        db.commit()

        total_people = adults + children + students
        totalCost = totalStudentCost + totalChildCost + totalAdultCost

        return render_template("confirm.html",
                                date=selected_date,
                                people = total_people,
                                
                                adults = adults,
                                adultCost = adultCost,
                                totalAdultCost = totalAdultCost,
                                
                                children = children,
                                childCost = childCost,
                                totalChildCost = totalChildCost,
                                
                                students = students,
                                studentCost = studentCost,
                                totalStudentCost = totalStudentCost,
                                
                                totalCost = totalCost)
    
    return render_template("booking.html")

@app.route("/my-bookings")
def my_bookings():
    if "user_id" not in session:
        return redirect("/login")
    db = get_db()
    c = db.cursor()
    c.execute("SELECT date FROM bookings WHERE user_id=?", (session["user_id"],))
    rows = c.fetchall()
    return render_template("bookings.html", bookings=rows)

@app.route("/cancel-bookings", methods = ['GET', 'POST'])
def cancel_bookings():
        if "user_id" not in session:
            return redirect("/login")
        
        selected_ids = request.form.getlist("booking_id")

        if selected_ids:
            db = get_db()
            c = db.cursor()
            c.execute("SELECT id, date FROM bookings WHERE user_id=?", (session["user_id"],))
            rows = c.fetchall()

            db.commit()
        return render_template("bookings.html", bookings=rows)

@app.route("/education")
def education():
    db = get_db()
    #Return each row as a dictionary so can access by the name e.g. article['title']
    db.row_factory = sqlite3.Row  # <--- allows named access
    c = db.cursor()

    articles = c.execute("""
        SELECT * FROM education
    """).fetchall()
    db.close() 
    return render_template("education.html", articles=articles)

@app.route("/article/<int:article_id>")
def article_detail(article_id):
    print(f"articleid{article_id}")
    db = get_db()
    #Return each row as a dictionary so can access by the name e.g. article['title']
    db.row_factory = sqlite3.Row
    c = db.cursor()

    article = c.execute("""
        SELECT * FROM education WHERE id=?
    """, (article_id,)).fetchone()

    if article is None:
        return "Article not found", 404
    db.close() 
    return render_template("article_detail.html", article=article)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

if __name__ == "__main__":
    init_db()
    app.run(debug=True)