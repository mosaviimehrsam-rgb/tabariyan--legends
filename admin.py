from flask import Blueprint, render_template_string, request, redirect, url_for, session, flash
import sqlite3
import os
from functools import wraps

admin = Blueprint("admin", __name__, url_prefix="/admin")

DB_NAME = "tabariyan_admin.db"

ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "CHANGE_THIS_PASSWORD")
SECRET_KEY = os.environ.get("SECRET_KEY", "CHANGE_THIS_SECRET_KEY")


def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_admin_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS admin_news (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS admin_matches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            opponent TEXT NOT NULL,
            match_date TEXT,
            match_time TEXT,
            location TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS admin_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender TEXT,
            message TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


init_admin_db()


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("admin_logged_in"):
            return redirect(url_for("admin.admin_login"))
        return f(*args, **kwargs)
    return decorated


STYLE = """
<style>
* { box-sizing:border-box; }
body {
    margin:0; font-family:Arial,sans-serif;
    background:radial-gradient(circle at top,#3b1609 0%,#170d0a 42%,#090909 100%);
    color:#fff;
}
header {
    background:linear-gradient(120deg,#ff3d00,#ff7a00,#b51212);
    padding:25px; text-align:center;
    box-shadow:0 5px 25px rgba(255,75,0,.28);
}
header h1 {margin:0}
nav {
    display:flex; flex-wrap:wrap; gap:10px;
    justify-content:center; padding:15px;
}
nav a {
    color:white; text-decoration:none;
    background:linear-gradient(135deg,#59200d,#8f260b);
    border:1px solid #d94b16;
    padding:12px 18px; border-radius:10px;
    transition:.2s ease;
}
nav a:hover {
    background:linear-gradient(135deg,#ff4b00,#ff8c00);
    transform:translateY(-2px);
}
.container {max-width:1000px; margin:auto; padding:20px}
.card {
    background:linear-gradient(145deg,#24140f,#17100d);
    border:1px solid #713015;
    box-shadow:0 8px 24px rgba(0,0,0,.28);
    border-radius:14px; padding:20px; margin-bottom:20px;
}
input,textarea {
    width:100%; padding:12px; margin:8px 0;
    border:1px solid #91401c; border-radius:8px;
    background:#100c0a; color:white;
}
input:focus,textarea:focus {
    outline:none; border-color:#ff6a00;
    box-shadow:0 0 0 2px rgba(255,106,0,.18);
}
button {
    background:linear-gradient(120deg,#f04400,#ff8a00);
    color:white; border:0;
    border-radius:8px; padding:12px 20px; cursor:pointer;
    font-weight:bold;
}
button:hover {background:linear-gradient(120deg,#c92d00,#ed6500)}
.item {
    background:#32190f; border:1px solid #713015;
    padding:15px; border-radius:10px; margin:10px 0;
}
.small {color:#d7a58b}
a.delete {color:#ff795c}
.grid {
    display:grid; grid-template-columns:repeat(auto-fit,minmax(180px,1fr));
    gap:15px;
}
.stat {font-size:26px; font-weight:bold; color:#ff8a00}
</style>
"""

LOGIN_HTML = """
<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ورود مدیریت</title>
""" + STYLE + """
</head>
<body>
<header><h1>💙 PHONIX NOWSHAHR ❤️</h1><p>ورود به پنل مدیریت</p></header>
<div class="container">
<div class="card">
<h2>ورود مدیر</h2>
<form method="POST">
<input name="password" type="password" placeholder="رمز مدیریت" required>
<button type="submit">ورود به پنل</button>
</form>
<p style="color:#ff667e">{{ error }}</p>
</div>
</div>
</body>
</html>
"""

DASHBOARD_HTML = """
<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>پنل مدیریت TABARIYAN CITY</title>
""" + STYLE + """
</head>
<body>

<header>
<h1>💙 TABARIYAN CITY ❤️</h1>
<p>پنل مدیریت سایت</p>
</header>

<nav>
<a href="{{ url_for('admin.dashboard') }}">داشبورد</a>
<a href="{{ url_for('admin.news_page') }}">اخبار</a>
<a href="{{ url_for('admin.matches_page') }}">مسابقات</a>
<a href="{{ url_for('admin.messages_page') }}">پیام‌ها</a>
<a href="{{ url_for('admin.admin_logout') }}">خروج</a>
</nav>

<div class="container">

<div class="grid">
<div class="card"><h3>اخبار</h3><div class="stat">{{ news_count }}</div></div>
<div class="card"><h3>مسابقات</h3><div class="stat">{{ match_count }}</div></div>
<div class="card"><h3>پیام‌ها</h3><div class="stat">{{ message_count }}</div></div>
</div>

<div class="card">
<h2>خوش آمدی مدیر 👋</h2>
<p>از این پنل می‌تونی اخبار، مسابقات و پیام‌های سایت رو مدیریت کنی.</p>
<p class="small">TABARIYAN CITY | مدیریت سایت</p>
</div>

</div>
</body>
</html>
"""

NEWS_HTML = """
<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>مدیریت اخبار</title>
""" + STYLE + """
</head><body>
<header><h1>مدیریت اخبار</h1></header>
<nav>
<a href="{{ url_for('admin.dashboard') }}">داشبورد</a>
<a href="{{ url_for('admin.matches_page') }}">مسابقات</a>
<a href="{{ url_for('admin.messages_page') }}">پیام‌ها</a>
<a href="{{ url_for('admin.admin_logout') }}">خروج</a>
</nav>
<div class="container">
<div class="card">
<h2>افزودن خبر جدید</h2>
<form method="POST">
<input name="title" placeholder="عنوان خبر" required>
<textarea name="content" rows="5" placeholder="متن خبر..." required></textarea>
<button type="submit">ثبت خبر</button>
</form>
</div>
<div class="card">
<h2>خبرهای ثبت شده</h2>
{% for n in news %}
<div class="item">
<h3>{{ n.title }}</h3>
<p>{{ n.content }}</p>
<p class="small">{{ n.created_at }}</p>
<a class="delete" href="{{ url_for('admin.delete_news', news_id=n.id) }}">حذف خبر</a>
</div>
{% else %}
<p>هنوز خبری ثبت نشده.</p>
{% endfor %}
</div>
</div></body></html>
"""

MATCHES_HTML = """
<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>مدیریت مسابقات</title>
""" + STYLE + """
</head><body>
<header><h1>مدیریت مسابقات</h1></header>
<nav>
<a href="{{ url_for('admin.dashboard') }}">داشبورد</a>
<a href="{{ url_for('admin.news_page') }}">اخبار</a>
<a href="{{ url_for('admin.messages_page') }}">پیام‌ها</a>
<a href="{{ url_for('admin.admin_logout') }}">خروج</a>
</nav>
<div class="container">
<div class="card">
<h2>ثبت مسابقه</h2>
<form method="POST">
<input name="opponent" placeholder="نام تیم مقابل" required>
<input name="match_date" placeholder="تاریخ مسابقه">
<input name="match_time" placeholder="ساعت مسابقه">
<input name="location" placeholder="محل مسابقه">
<button type="submit">ثبت مسابقه</button>
</form>
</div>
<div class="card">
<h2>مسابقات ثبت‌شده</h2>
{% for m in matches %}
<div class="item">
<h3>TABARIYAN CITY VS {{ m.opponent }}</h3>
<p>📅 {{ m.match_date }} | ⏰ {{ m.match_time }}</p>
<p>📍 {{ m.location }}</p>
<a class="delete" href="{{ url_for('admin.delete_match', match_id=m.id) }}">حذف مسابقه</a>
</div>
{% else %}
<p>مسابقه‌ای ثبت نشده.</p>
{% endfor %}
</div>
</div></body></html>
"""

MESSAGES_HTML = """
<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>پیام‌های مدیر</title>
""" + STYLE + """
</head><body>
<header><h1>پیام‌های دریافتی</h1></header>
<nav>
<a href="{{ url_for('admin.dashboard') }}">داشبورد</a>
<a href="{{ url_for('admin.news_page') }}">اخبار</a>
<a href="{{ url_for('admin.matches_page') }}">مسابقات</a>
<a href="{{ url_for('admin.admin_logout') }}">خروج</a>
</nav>
<div class="container">
<div class="card">
<h2>پیام‌ها</h2>
{% for m in messages %}
<div class="item">
<strong>{{ m.sender or 'ناشناس' }}</strong>
<p>{{ m.message }}</p>
<p class="small">{{ m.created_at }}</p>
<a class="delete" href="{{ url_for('admin.delete_message', message_id=m.id) }}">حذف پیام</a>
</div>
{% else %}
<p>پیامی موجود نیست.</p>
{% endfor %}
</div>
</div></body></html>
"""


@admin.route("/", methods=["GET"])
@login_required
def dashboard():
    conn = get_db()
    news_count = conn.execute("SELECT COUNT(*) FROM admin_news").fetchone()[0]
    match_count = conn.execute("SELECT COUNT(*) FROM admin_matches").fetchone()[0]
    message_count = conn.execute("SELECT COUNT(*) FROM admin_messages").fetchone()[0]
    conn.close()

    return render_template_string(
        DASHBOARD_HTML,
        news_count=news_count,
        match_count=match_count,
        message_count=message_count
    )


@admin.route("/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        password = request.form.get("password", "")

        if password == ADMIN_PASSWORD:
            session.clear()
            session["admin_logged_in"] = True
            return redirect(url_for("admin.dashboard"))

        return render_template_string(LOGIN_HTML, error="رمز اشتباه است!")

    return render_template_string(LOGIN_HTML, error="")


@admin.route("/logout")
def admin_logout():
    session.clear()
    return redirect(url_for("admin.admin_login"))


@admin.route("/news", methods=["GET", "POST"])
@login_required
def news_page():
    conn = get_db()

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        content = request.form.get("content", "").strip()

        if title and content:
            conn.execute(
                "INSERT INTO admin_news (title, content) VALUES (?, ?)",
                (title, content)
            )
            conn.commit()

    news = conn.execute(
        "SELECT * FROM admin_news ORDER BY id DESC"
    ).fetchall()

    conn.close()
    return render_template_string(NEWS_HTML, news=news)


@admin.route("/matches", methods=["GET", "POST"])
@login_required
def matches_page():
    conn = get_db()

    if request.method == "POST":
        opponent = request.form.get("opponent", "").strip()
        match_date = request.form.get("match_date", "").strip()
        match_time = request.form.get("match_time", "").strip()
        location = request.form.get("location", "").strip()

        if opponent:
            conn.execute("""
                INSERT INTO admin_matches
                (opponent, match_date, match_time, location)
                VALUES (?, ?, ?, ?)
            """, (opponent, match_date, match_time, location))
            conn.commit()

    matches = conn.execute(
        "SELECT * FROM admin_matches ORDER BY id DESC"
    ).fetchall()

    conn.close()
    return render_template_string(MATCHES_HTML, matches=matches)


@admin.route("/messages")
@login_required
def messages_page():
    conn = get_db()
    messages = conn.execute(
        "SELECT * FROM admin_messages ORDER BY id DESC"
    ).fetchall()
    conn.close()

    return render_template_string(MESSAGES_HTML, messages=messages)


@admin.route("/delete-news/<int:news_id>")
@login_required
def delete_news(news_id):
    conn = get_db()
    conn.execute("DELETE FROM admin_news WHERE id=?", (news_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("admin.news_page"))


@admin.route("/delete-match/<int:match_id>")
@login_required
def delete_match(match_id):
    conn = get_db()
    conn.execute("DELETE FROM admin_matches WHERE id=?", (match_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("admin.matches_page"))


@admin.route("/delete-message/<int:message_id>")
@login_required
def delete_message(message_id):
    conn = get_db()
    conn.execute("DELETE FROM admin_messages WHERE id=?", (message_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("admin.messages_page"))


