import sqlite3

# Connexion à la base locale
conn = sqlite3.connect('decodeurs.db')
cursor = conn.cursor()

# Liste des adresses IP à insérer (de 127.0.10.1 à 127.0.10.12)
decodeurs_ips = [f"127.0.10.{i}" for i in range(1, 13)]

# Compteur pour suivre combien sont insérés
ajoutes = 0

# Boucle d'insertion
for ip in decodeurs_ips:
    try:
        cursor.execute("INSERT INTO decodeurs (adresse_ip) VALUES (?)", (ip,))
        ajoutes += 1
    except sqlite3.IntegrityError:
        # L'adresse IP existe déjà — on ne fait rien
        pass

# Sauvegarde et fermeture
conn.commit()
conn.close()

# Résultat en console
print(f" Décodeurs initialisés. {ajoutes} ajoutés à la base.")
