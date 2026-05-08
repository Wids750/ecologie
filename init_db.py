import sqlite3

conn = sqlite3.connect('eco.db')
c = conn.cursor()

c.execute('''
CREATE TABLE IF NOT EXISTS utilisateurs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    mdp_hash TEXT NOT NULL,
    bio TEXT DEFAULT ''
)
''')

c.execute('''
CREATE TABLE IF NOT EXISTS cartes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    image TEXT NOT NULL,
    titre TEXT NOT NULL,
    description TEXT NOT NULL
)
''')

c.execute('''
CREATE TABLE IF NOT EXISTS likes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    carte_id INTEGER NOT NULL,
    UNIQUE(user_id, carte_id)
)
''')

count = c.execute("SELECT COUNT(*) FROM cartes").fetchone()[0]
if count == 0:
    cartes = [
        ('foret.jpg',     '🌳 Planter un arbre',          'Plantez localement pour aider la planète.'),
        ('recyclage.jpg', '♻️ Recycler évite la pollution', 'Trier ses déchets protège les océans.'),
        ('velo.jpg',      '🚲 Aller en vélo',              'Le vélo remplace la voiture sur les petits trajets.'),
        ('eau_pluie.jpg', '💧 Récupérer l\'eau de pluie',  'Cela économise l\'eau potable.'),
        ('plastique.jpg', '🚫 Éviter le plastique',        'Le plastique pollue pendant très longtemps.'),
        ('viande.jpg',    '🍖 Réduire la viande',          'Cela diminue l\'impact carbone.'),
        ('avion.jpg',     '✈️ Éviter l\'avion',            'Le train est souvent meilleur pour la planète.'),
        ('gaspillage.jpg','🗑️ Zéro gaspillage',           'Le gaspillage alimentaire est un gros problème.'),
    ]
    c.executemany('INSERT INTO cartes (image, titre, description) VALUES (?, ?, ?)', cartes)
    print("✅ Cartes insérées.")
else:
    print("ℹ️ Cartes déjà présentes.")

conn.commit()
conn.close()
print("✅ Base eco.db prête !")
