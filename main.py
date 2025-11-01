from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from supabase import create_client, Client
from werkzeug.security import generate_password_hash, check_password_hash
import os, random, string
from datetime import datetime

app = Flask(__name__)
app.secret_key = os.urandom(24)

# ---------- Supabase ----------
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# ---------- Головна ----------
@app.route('/')
def home():
    if 'user' in session:
        return redirect(url_for("dashboard"))
    return render_template("home.html")

# ---------- Реєстрація ----------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        nickname = request.form.get('nickname')
        password = request.form.get('password')

        existing = supabase.table("users").select("id").eq("nickname", nickname).execute()
        if existing.data:
            flash("Нікнейм вже використовується!", "error")
            return redirect(url_for("register"))

        hashed_password = generate_password_hash(password)
        supabase.table("users").insert({
            "nickname": nickname,
            "password": hashed_password
        }).execute()

        session['user'] = nickname
        return redirect(url_for("lobby_menu"))

    return render_template("register.html")

# ---------- Логін ----------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        nickname = request.form.get('nickname')
        password = request.form.get('password')

        user = supabase.table("users").select("*").eq("nickname", nickname).execute()
        if user.data and check_password_hash(user.data[0]['password'], password):
            session['user'] = nickname
            return redirect(url_for("lobby_menu"))
        flash("Невірний нікнейм або пароль!", "error")
    return render_template("login.html")

# ---------- Меню лоббі ----------
@app.route('/lobby_menu')
def lobby_menu():
    if 'user' not in session:
        return redirect(url_for("login"))
    return render_template("lobby_menu.html")

# ---------- Створити лоббі ----------
@app.route('/create_lobby')
def create_lobby():
    if 'user' not in session:
        return redirect(url_for("login"))

    code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))
    supabase.table("lobbies").insert({
        "code": code,
        "host": session['user'],
        "created_at": str(datetime.now())
    }).execute()

    supabase.table("lobby_players").insert({
        "lobby_code": code,
        "nickname": session['user']
    }).execute()

    return redirect(url_for("lobby", code=code))

# ---------- Приєднатися до лоббі ----------
@app.route('/join_lobby', methods=['POST'])
def join_lobby():
    code = request.form.get('lobby_code').upper()
    nickname = session.get('user')

    lobby = supabase.table("lobbies").select("*").eq("code", code).execute()
    if not lobby.data:
        flash("Такого лоббі не існує!", "error")
        return redirect(url_for("lobby_menu"))

    existing = supabase.table("lobby_players").select("*").eq("lobby_code", code).eq("nickname", nickname).execute()
    if not existing.data:
        supabase.table("lobby_players").insert({
            "lobby_code": code,
            "nickname": nickname
        }).execute()

    return redirect(url_for("lobby", code=code))

# ---------- Сторінка лоббі ----------
@app.route('/lobby/<code>')
def lobby(code):
    if 'user' not in session:
        return redirect(url_for("login"))
    return render_template("lobby.html", code=code)

# ---------- Polling для гравців ----------
@app.route('/poll_lobby/<code>')
def poll_lobby(code):
    players = supabase.table("lobby_players").select("nickname").eq("lobby_code", code).execute().data
    return jsonify(players)

# ---------- Вихід ----------
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for("home"))

if __name__ == '__main__':
    app.run(debug=True)
