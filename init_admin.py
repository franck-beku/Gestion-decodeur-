import sqlite3
import hashlib

# Connexion à la base de données
conn = sqlite3.connect('decodeurs.db')
cursor = conn.cursor()

#  Création des tables si elles n'existent pas
cursor.execute("""
CREATE TABLE IF NOT EXISTS utilisateurs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    mot_de_passe TEXT NOT NULL,
    role TEXT CHECK(role IN ('admin', 'client')) NOT NULL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS decodeurs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    adresse_ip TEXT NOT NULL UNIQUE,
    client_id INTEGER,
    FOREIGN KEY (client_id) REFERENCES utilisateurs(id)
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS chaines (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    adresse_ip TEXT NOT NULL,
    nom_chaine TEXT NOT NULL,
    UNIQUE(adresse_ip, nom_chaine)
)
""")

#  Vérification s’il existe déjà un admin
cursor.execute("SELECT * FROM utilisateurs WHERE role = 'admin'")
admin_existant = cursor.fetchone()

if admin_existant:
    print(" Un administrateur existe déjà dans la base.")
else:
    #  Création d’un administrateur par défaut
    nom = "Admin Principal"
    email = "admin@uqtr.com"
    mot_de_passe = "admin123"
    mot_de_passe_hash = hashlib.sha256(mot_de_passe.encode()).hexdigest()

    cursor.execute("""
        INSERT INTO utilisateurs (nom, email, mot_de_passe, role)
        VALUES (?, ?, ?, ?)
    """, (nom, email, mot_de_passe_hash, "admin"))

    conn.commit()
    print(" Administrateur par défaut créé avec succès.")

# Fermeture propre
conn.close()