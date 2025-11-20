import sys
import os

# Forcer Python à trouver le bon dossier app/
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app import create_app  # Ne change pas cette ligne

app = create_app()

if __name__ == '__main__':
    app.run(debug=True)
