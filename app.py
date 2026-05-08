from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import hashlib
import os
from functools import wraps

app = Flask(__name__)
app.secret_key = "cle_secrete_eco_swipe"

# ─────────────────────────────────────────────
# BASE DE DONNÉES
# ─────────────────────────────────────────────

DB_PATH = os.path.join(os.path.dirname(__file__), "eco.db")

def get_db():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    return db

def init_db():
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS utilisateurs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nom TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                mdp_hash TEXT NOT NULL,
                bio TEXT DEFAULT ''
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS cartes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                image TEXT NOT NULL,
                titre TEXT NOT NULL,
                description TEXT NOT NULL
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS likes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                carte_id INTEGER NOT NULL,
                UNIQUE(user_id, carte_id)
            )
        """)
        count = db.execute("SELECT COUNT(*) AS c FROM cartes").fetchone()["c"]
        if count == 0:
            cartes_data = [
                ("foret.jpg",     "Planter un arbre",            "Plantez localement pour aider la planete."),
                ("recyclage.jpg", "Recycler evite la pollution",  "Trier ses dechets protege les oceans."),
                ("velo.jpg",      "Aller en velo",                "Le velo remplace la voiture sur les petits trajets."),
                ("eau_pluie.jpg", "Recuperer l'eau de pluie",     "Cela economise l'eau potable."),
                ("plastique.jpg", "Eviter le plastique",          "Le plastique pollue pendant tres longtemps."),
                ("viande.jpg",    "Reduire la viande",            "Cela diminue l'impact carbone."),
                ("avion.jpg",     "Eviter l'avion",               "Le train est souvent meilleur pour la planete."),
                ("gaspillage.jpg","Zero gaspillage",              "Le gaspillage alimentaire est un gros probleme."),
            ]
            db.executemany(
                "INSERT INTO cartes (image, titre, description) VALUES (?, ?, ?)",
                cartes_data
            )
        db.commit()

# IMPORTANT : appelé au démarrage, même par Gunicorn sur Render
init_db()

# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────

def hash_mdp(mdp):
    return hashlib.sha256(mdp.encode()).hexdigest()

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash("Connecte-toi d'abord.", "error")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

# ─────────────────────────────────────────────
# ROUTES AUTH
# ─────────────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        nom   = request.form['nom']
        email = request.form['email']
        mdp   = request.form['mdp']
        with get_db() as db:
            existing = db.execute("SELECT id FROM utilisateurs WHERE email = ?", (email,)).fetchone()
            if existing:
                flash('Email deja utilise.', 'error')
                return redirect(url_for('register'))
            db.execute(
                "INSERT INTO utilisateurs (nom, email, mdp_hash) VALUES (?, ?, ?)",
                (nom, email, hash_mdp(mdp))
            )
            db.commit()
            user = db.execute("SELECT id FROM utilisateurs WHERE email = ?", (email,)).fetchone()
            session['user_id'] = user['id']
            session['email']   = email
        flash('Compte cree ! Bienvenue', 'success')
        return redirect(url_for('eco_swipe'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        mdp   = request.form['mdp']
        with get_db() as db:
            user = db.execute("SELECT * FROM utilisateurs WHERE email = ?", (email,)).fetchone()
        if user and user['mdp_hash'] == hash_mdp(mdp):
            session['user_id'] = user['id']
            session['email']   = email
            flash('Connexion reussie !', 'success')
            return redirect(url_for('eco_swipe'))
        flash('Email ou mot de passe incorrect.', 'error')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Deconnexion.', 'info')
    return redirect(url_for('index'))

# ─────────────────────────────────────────────
# ROUTES PROFIL
# ─────────────────────────────────────────────

@app.route('/profile')
@login_required
def profile():
    with get_db() as db:
        user = db.execute("SELECT * FROM utilisateurs WHERE id = ?", (session['user_id'],)).fetchone()
    return render_template('profile.html', user=user)

@app.route('/edit', methods=['GET', 'POST'])
@login_required
def edit():
    with get_db() as db:
        user = db.execute("SELECT * FROM utilisateurs WHERE id = ?", (session['user_id'],)).fetchone()
    if request.method == 'POST':
        bio = request.form['bio']
        with get_db() as db:
            db.execute("UPDATE utilisateurs SET bio = ? WHERE id = ?", (bio, session['user_id']))
            db.commit()
        flash('Profil mis a jour !', 'success')
        return redirect(url_for('profile'))
    return render_template('edit_profile.html', user=user)

@app.route('/delete')
@login_required
def delete():
    with get_db() as db:
        db.execute("DELETE FROM utilisateurs WHERE id = ?", (session['user_id'],))
        db.execute("DELETE FROM likes WHERE user_id = ?", (session['user_id'],))
        db.commit()
    session.clear()
    flash('Compte supprime.', 'info')
    return redirect(url_for('index'))

# ─────────────────────────────────────────────
# ROUTES ECO SWIPE
# ─────────────────────────────────────────────

@app.route('/eco_swipe')
@login_required
def eco_swipe():
    with get_db() as db:
        carte = db.execute("""
            SELECT * FROM cartes
            WHERE id NOT IN (
                SELECT carte_id FROM likes WHERE user_id = ?
            )
            ORDER BY id ASC
            LIMIT 1
        """, (session['user_id'],)).fetchone()
    return render_template('eco_swipe.html', carte=carte)

@app.route('/like/<int:carte_id>')
@login_required
def like(carte_id):
    with get_db() as db:
        db.execute(
            "INSERT OR IGNORE INTO likes (user_id, carte_id) VALUES (?, ?)",
            (session['user_id'], carte_id)
        )
        db.commit()
    return redirect(url_for('eco_swipe'))

@app.route('/dislike/<int:carte_id>')
@login_required
def dislike(carte_id):
    with get_db() as db:
        db.execute(
            "INSERT OR IGNORE INTO likes (user_id, carte_id) VALUES (?, ?)",
            (session['user_id'], carte_id)
        )
        db.commit()
    return redirect(url_for('eco_swipe'))

@app.route('/mes_aimes')
@login_required
def mes_aimes():
    with get_db() as db:
        aimes = db.execute("""
            SELECT cartes.* FROM cartes
            JOIN likes ON cartes.id = likes.carte_id
            WHERE likes.user_id = ?
            ORDER BY cartes.id ASC
        """, (session['user_id'],)).fetchall()
    return render_template('mes_aimes.html', aimes=aimes)

# ─────────────────────────────────────────────
# LANCEMENT LOCAL
# ─────────────────────────────────────────────

if __name__ == '__main__':
    app.run(debug=True)
