import requests
from app.models.db import BaseDeDonnees

class ServiceGestionDecodeur:
    """
    Service métier qui gère la logique des décodeurs :
    assignation, état via API REST, chaînes, retrait, etc.
    """

    def __init__(self):
        self.bd = BaseDeDonnees()
        self.api_url = "https://wflageol-uqtr.net/decoder"
        self.code_permanent = "BEKV72270200"  # Identifiant requis pour l’API

    # =====================================================
    #  ASSIGNATION ET DÉSASSIGNATION
    # =====================================================

    def assigner_decodeur_a_client(self, id_client, ip_decodeur):
        """ Associe un décodeur à un client si disponible. """
        if not self.bd.decodeur_est_disponible(ip_decodeur):
            return False, "Décodeur déjà assigné à un autre client."
        success = self.bd.assigner_decodeur(id_client, ip_decodeur)
        if success:
            return True, f"Décodeur {ip_decodeur} assigné avec succès."
        return False, "Erreur lors de l'assignation."

    def retirer_decodeur_du_client(self, ip_decodeur, id_client):
        """ Supprime le lien entre le client et le décodeur. """
        if not self.bd.verifier_association_decodeur(ip_decodeur, id_client):
            return False, "Ce décodeur n'est pas lié à ce client."
        success = self.bd.mettre_client_id_null(ip_decodeur)
        if success:
            return True, f"Décodeur {ip_decodeur} retiré avec succès."
        return False, "Erreur lors du retrait du décodeur."

    def lister_decodeurs_disponibles(self):
        """
        Récupère la liste des adresses IP de tous les décodeurs disponibles.
        Un décodeur est considéré comme disponible si :
          - son client_id est NULL
          - OU son client_id ne correspond à aucun utilisateur existant
        """
        try:
            #  Étape 1 : Récupérer tous les client_id existants
            curseur_clients = self.bd.conn.execute("SELECT id FROM utilisateurs")
            ids_existants = {row["id"] for row in curseur_clients.fetchall()}

            #  Étape 2 : Récupérer tous les décodeurs
            curseur = self.bd.conn.execute("""
                SELECT adresse_ip, client_id FROM decodeurs
            """)
            lignes = curseur.fetchall()

            #  Étape 3 : Filtrer les décodeurs disponibles
            decodeurs_disponibles = []
            for ligne in lignes:
                client_id = ligne["client_id"]
                # Disponible si aucun client ou client supprimé
                if client_id is None or client_id not in ids_existants:
                    decodeurs_disponibles.append(ligne["adresse_ip"])

            return decodeurs_disponibles

        except Exception as e:
            print(f"[ERREUR] lister_decodeurs_disponibles : {e}")
            return []

    def lister_tous_les_decodeurs(self):
        """ Récupère tous les décodeurs avec nom du client. """
        try:
            query = """
                SELECT d.adresse_ip, d.client_id, u.nom AS nom_client
                FROM decodeurs d
                LEFT JOIN utilisateurs u ON d.client_id = u.id
            """
            curseur = self.bd.conn.execute(query)
            return curseur.fetchall()
        except Exception as e:
            print(f"[ERREUR] lister_tous_les_decodeurs : {e}")
            return []

    def lister_decodeurs_du_client(self, id_client):
        """ Récupère les décodeurs appartenant à un client. """
        try:
            curseur = self.bd.conn.execute("""
                SELECT adresse_ip FROM decodeurs
                WHERE client_id = ?
            """, (id_client,))
            lignes = curseur.fetchall()
            return [row["adresse_ip"] for row in lignes]
        except Exception as e:
            print(f"[ERREUR] lister_decodeurs_du_client : {e}")
            return []

    def get_client_id_from_decodeur(self, adresse_ip):
        """
        Retourne l’ID du client auquel un décodeur est assigné.
        """
        try:
            curseur = self.bd.conn.execute("""
                SELECT client_id FROM decodeurs WHERE adresse_ip = ?
            """, (adresse_ip,))
            row = curseur.fetchone()
            return row["client_id"] if row else None
        except Exception as e:
            print(f"[ERREUR] get_client_id_from_decodeur : {e}")
            return None

    def client_a_plusieurs_decodeurs(self, id_client):
        """
        Vérifie si un client possède au moins deux décodeurs.
        """
        try:
            curseur = self.bd.conn.execute("""
                SELECT COUNT(*) as total FROM decodeurs WHERE client_id = ?
            """, (id_client,))
            row = curseur.fetchone()
            return row["total"] >= 2
        except Exception as e:
            print(f"[ERREUR] client_a_plusieurs_decodeurs : {e}")
            return False

    # =====================================================
    #  API : ÉTAT
    # =====================================================

    def obtenir_etat_decodeur(self, ip, id_utilisateur, role):
        """ Appelle l’API REST pour obtenir l’état du décodeur. """
        if role == "client":
            if not self.bd.verifier_association_decodeur(ip, id_utilisateur):
                return None, "Accès refusé pour ce décodeur."
        payload = {
            "id": self.code_permanent,
            "address": ip,
            "action": "info"
        }
        try:
            response = requests.post(self.api_url, json=payload)
            data = response.json()
            if data["response"] == "OK":
                return {
                    "adresse_ip": ip,
                    "etat": data.get("state"),
                    "dernier_redemarrage": data.get("lastRestart"),
                    "derniere_reinit": data.get("lastReinit")
                }, "Succès"
            else:
                return None, f"Erreur API : {data.get('message', 'inconnue')}"
        except Exception as e:
            return None, f"Erreur réseau : {str(e)}"

    # =====================================================
    #  API : ACTIONS
    # =====================================================

    def executer_action_decodeur(self, ip, action, id_utilisateur):
        """ Appelle le simulateur REST pour effectuer une action sur un décodeur. """
        payload = {
            "id": self.code_permanent,
            "address": ip,
            "action": action
        }
        try:
            response = requests.post(self.api_url, json=payload)
            data = response.json()
            if data["response"] == "OK":
                return True, f"Action « {action} » envoyée au décodeur {ip}."
            else:
                return False, f"Erreur du simulateur : {data.get('message', 'Erreur inconnue')}"
        except Exception as e:
            return False, f"Erreur de communication avec le simulateur : {str(e)}"

    # =====================================================
    # CHAÎNES
    # =====================================================

    def ajouter_chaine_a_decodeur(self, ip, nom_chaine):
        """ Ajoute une chaîne si elle n’est pas déjà associée. """
        if self.bd.chaine_deja_presente(ip, nom_chaine):
            return False, "Cette chaîne est déjà présente."
        success = self.bd.enregistrer_chaine(ip, nom_chaine)
        if success:
            return True, f"Chaîne « {nom_chaine} » ajoutée à {ip}."
        else:
            return False, "Erreur lors de l'ajout de la chaîne."

    def retirer_chaine_du_decodeur(self, ip, nom_chaine):
        """ Retire une chaîne associée à un décodeur. """
        if not self.bd.chaine_deja_presente(ip, nom_chaine):
            return False, "Cette chaîne n'est pas associée à ce décodeur."
        success = self.bd.supprimer_chaine(ip, nom_chaine)
        if success:
            return True, f"Chaîne « {nom_chaine} » retirée de {ip}."
        else:
            return False, "Erreur lors de la suppression de la chaîne."

    def lister_chaines_decodeur(self, ip):
        """ Liste toutes les chaînes liées à une adresse IP. """
        return self.bd.get_chaines_decodeur(ip)

    # =====================================================
    #  SUPPRESSION PAR ROUTE (interface)
    # =====================================================

    def supprimer_chaine(self, ip, nom_chaine):
        """
        Supprime une chaîne associée à un décodeur dans la base de données.
        Appelée depuis la route Flask avec vérification de l’existence.
        """
        if not self.bd.chaine_deja_presente(ip, nom_chaine):
            return False, "Cette chaîne n'est pas associée à ce décodeur."
        success = self.bd.supprimer_chaine(ip, nom_chaine)
        if success:
            return True, f"Chaîne « {nom_chaine} » retirée de {ip}."
        else:
            return False, "Erreur lors de la suppression de la chaîne."
