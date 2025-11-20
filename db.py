import sqlite3

class BaseDeDonnees:
    """
    Cette classe encapsule toutes les opérations vers la base de données SQLite.
    Elle agit comme couche de persistance (DAO).
    """

    def __init__(self, db_path='decodeurs.db'):
        """
        Initialise la connexion à la base SQLite.
        """
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row  # Résultats sous forme de dictionnaires
        print("[INFO] Connexion à la base de données établie.")
        self.creer_table_notifications_si_absente()
    # =====================================================
    # UTILISATEURS
    # =====================================================

    def inserer_nouveau_utilisateur(self, nom, email, mot_de_passe, role):
        """ Insère un nouvel utilisateur dans la table utilisateurs. """
        try:
            self.conn.execute("""
                INSERT INTO utilisateurs (nom, email, mot_de_passe, role)
                VALUES (?, ?, ?, ?)
            """, (nom, email, mot_de_passe, role))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"[ERREUR] Insertion utilisateur : {e}")
            return False

    def lister_clients(self):
        """ Retourne tous les utilisateurs ayant le rôle 'client'. """
        try:
            curseur = self.conn.execute("""
                SELECT id, nom, email FROM utilisateurs WHERE role = 'client'
            """)
            return curseur.fetchall()
        except Exception as e:
            print(f"[ERREUR] lister_clients : {e}")
            return []

    def trouver_utilisateur_par_email(self, email):
        """ Recherche un utilisateur par son adresse courriel. """
        try:
            curseur = self.conn.execute("""
                SELECT * FROM utilisateurs WHERE email = ?
            """, (email,))
            return curseur.fetchone()
        except Exception as e:
            print(f"[ERREUR] trouver_utilisateur_par_email : {e}")
            return None

    def supprimer_utilisateur_par_id(self, utilisateur_id):
        """
        Supprime un utilisateur en s'assurant de désassigner
        tous les décodeurs qui lui étaient associés.
        """
        try:
            #  Étape 1 : mettre client_id à NULL dans les décodeurs
            self.conn.execute("""
                UPDATE decodeurs SET client_id = NULL
                WHERE client_id = ?
            """, (utilisateur_id,))

            #  Étape 2 : supprimer le client de la table utilisateurs
            self.conn.execute("DELETE FROM utilisateurs WHERE id = ?", (utilisateur_id,))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"[ERREUR] Suppression utilisateur : {e}")
            return False

    # =====================================================
    #  DÉCODEURS
    # =====================================================

    def decodeur_est_disponible(self, adresse_ip):
        """
        Vérifie si le décodeur est disponible pour assignation.
        Un décodeur est considéré disponible si :
        - Il n’a pas de client assigné (client_id IS NULL)
        - OU il a un client_id, mais ce client n'existe plus dans la table utilisateurs
        """
        try:
            curseur = self.conn.execute("""
                SELECT d.client_id, u.id as id_client_existant
                FROM decodeurs d
                LEFT JOIN utilisateurs u ON d.client_id = u.id
                WHERE d.adresse_ip = ?
            """, (adresse_ip,))
            row = curseur.fetchone()

            # Disponible si aucun client_id OU si client_id ne correspond à aucun utilisateur
            return (row["client_id"] is None) or (row["id_client_existant"] is None)

        except Exception as e:
            print(f"[ERREUR] decodeur_est_disponible (version améliorée) : {e}")
            return False

    def assigner_decodeur(self, id_client, adresse_ip):
        """ Assigne un décodeur à un client. """
        try:
            self.conn.execute("""
                UPDATE decodeurs
                SET client_id = ?
                WHERE adresse_ip = ?
            """, (id_client, adresse_ip))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"[ERREUR] assigner_decodeur : {e}")
            return False

    def mettre_client_id_null(self, adresse_ip):
        """ Désassigne un décodeur (client_id = NULL). """
        try:
            self.conn.execute("""
                UPDATE decodeurs
                SET client_id = NULL
                WHERE adresse_ip = ?
            """, (adresse_ip,))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"[ERREUR] mettre_client_id_null : {e}")
            return False

    def verifier_association_decodeur(self, adresse_ip, id_client):
        """ Vérifie si le décodeur est bien associé à ce client. """
        try:
            curseur = self.conn.execute("""
                SELECT * FROM decodeurs
                WHERE adresse_ip = ? AND client_id = ?
            """, (adresse_ip, id_client))
            return curseur.fetchone() is not None
        except Exception as e:
            print(f"[ERREUR] verifier_association_decodeur : {e}")
            return False

    # =====================================================
    #  CHAÎNES
    # =====================================================

    def get_chaines_decodeur(self, adresse_ip):
        """ Récupère toutes les chaînes associées à un décodeur. """
        try:
            curseur = self.conn.execute("""
                SELECT nom_chaine FROM chaines
                WHERE adresse_ip = ?
            """, (adresse_ip,))
            lignes = curseur.fetchall()
            return [ligne["nom_chaine"] for ligne in lignes]
        except Exception as e:
            print(f"[ERREUR] get_chaines_decodeur : {e}")
            return []

    def chaine_deja_presente(self, adresse_ip, nom_chaine):
        """ Vérifie si une chaîne existe déjà pour un décodeur. """
        try:
            curseur = self.conn.execute("""
                SELECT 1 FROM chaines
                WHERE adresse_ip = ? AND nom_chaine = ?
            """, (adresse_ip, nom_chaine))
            return curseur.fetchone() is not None
        except Exception as e:
            print(f"[ERREUR] chaine_deja_presente : {e}")
            return False

    def enregistrer_chaine(self, adresse_ip, nom_chaine):
        """ Ajoute une nouvelle chaîne pour un décodeur. """
        try:
            self.conn.execute("""
                INSERT INTO chaines (adresse_ip, nom_chaine)
                VALUES (?, ?)
            """, (adresse_ip, nom_chaine))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"[ERREUR] enregistrer_chaine : {e}")
            return False

    def supprimer_chaine(self, adresse_ip, nom_chaine):
        """
        Supprime une chaîne spécifique d’un décodeur dans la table chaines.
        Retourne True si supprimée, False sinon.
        """
        try:
            self.conn.execute("""
                DELETE FROM chaines
                WHERE adresse_ip = ? AND nom_chaine = ?
            """, (adresse_ip, nom_chaine))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"[ERREUR] supprimer_chaine : {e}")
            return False

    # =====================================================
    # FERMETURE DE CONNEXION
    # =====================================================

    def fermer(self):
        """ Ferme proprement la connexion SQLite. """
        self.conn.close()
        print("[INFO] Connexion à la base fermée.")


    # =====================================================
    # GESTION DES NOTIFICATIONS CLIENTS
    # =====================================================

    def creer_table_notifications_si_absente(self):
        """ Crée la table des notifications si elle n'existe pas encore. """
        try:
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS notifications (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    id_client INTEGER NOT NULL,
                    message TEXT NOT NULL,
                    date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    lu BOOLEAN DEFAULT 0
                )
            """)
            self.conn.commit()
            print("[INFO] Table 'notifications' vérifiée/créée avec succès.")
        except Exception as e:
            print(f"[ERREUR] Création table notifications : {e}")

    def ajouter_notification(self, id_client, message):
        """ Ajoute une nouvelle notification pour un client. """
        try:
            print(f"[DEBUG] Création d'une notification pour client {id_client} : {message}")
            self.conn.execute("""
                INSERT INTO notifications (id_client, message)
                VALUES (?, ?)
            """, (id_client, message))
            self.conn.commit()
        except Exception as e:
            print(f"[ERREUR] ajouter_notification : {e}")

    def get_notifications_non_lues(self, id_client):
        """ Récupère toutes les notifications non lues pour un client donné. """
        try:
            curseur = self.conn.execute("""
                SELECT id, message, date FROM notifications
                WHERE id_client = ? AND lu = 0
                ORDER BY date DESC
            """, (id_client,))
            return curseur.fetchall()
        except Exception as e:
            print(f"[ERREUR] get_notifications_non_lues : {e}")
            return []

    def marquer_notifications_lues(self, id_client):
        """ Marque toutes les notifications d’un client comme lues. """
        try:
            self.conn.execute("""
                UPDATE notifications SET lu = 1
                WHERE id_client = ?
            """, (id_client,))
            self.conn.commit()
        except Exception as e:
            print(f"[ERREUR] marquer_notifications_lues : {e}")
