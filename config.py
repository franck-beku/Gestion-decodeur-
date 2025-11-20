import os  # Pour gérer les chemins de fichiers dynamiquement

class Config:
    # Clé secrète pour gérer les sessions Flask (authentification, cookies...)
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev_secret_key_inf1007'

    # Chemin du fichier SQLite pour stocker les données
    DATABASE = os.path.join(os.path.dirname(__file__), 'decodeurs.db')
