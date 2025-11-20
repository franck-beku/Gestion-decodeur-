from app.models.db import BaseDeDonnees
from app.models.utilisateur import Client, Administrateur
import hashlib

class ServiceGestionUtilisateur:
    """
    Service métier pour gérer les opérations liées aux utilisateurs :
    - Authentification
    - Création de client
    - Suppression de client
    - Listing des clients
    """

    def __init__(self):
        # Initialise la connexion à la base via la classe BaseDeDonnees
        self.bd = BaseDeDonnees()

    def authentifier_utilisateur(self, email, mot_de_passe):
        """
        Authentifie un utilisateur à partir de son email et mot de passe.
        Retourne un objet Client ou Administrateur si trouvé et valide.
        """
        utilisateur_row = self.bd.trouver_utilisateur_par_email(email)

        if utilisateur_row:
            hash_saisi = hashlib.sha256(mot_de_passe.encode()).hexdigest()
            if hash_saisi == utilisateur_row["mot_de_passe"]:
                if utilisateur_row["role"] == "admin":
                    return Administrateur(
                        utilisateur_row["id"],
                        utilisateur_row["nom"],
                        utilisateur_row["email"],
                        utilisateur_row["mot_de_passe"]
                    )
                else:
                    return Client(
                        utilisateur_row["id"],
                        utilisateur_row["nom"],
                        utilisateur_row["email"],
                        utilisateur_row["mot_de_passe"]
                    )
        return None

    def creer_client(self, nom, email, mot_de_passe):
        """
        Crée un nouvel utilisateur avec le rôle 'client'.
        Retourne (success, message).
        """
        # Vérifie si le courriel est déjà utilisé
        if self.bd.trouver_utilisateur_par_email(email):
            return False, " Ce courriel est déjà utilisé."

        # Hash du mot de passe
        hash_mdp = hashlib.sha256(mot_de_passe.encode()).hexdigest()

        # Insertion dans la base
        success = self.bd.inserer_nouveau_utilisateur(nom, email, hash_mdp, role="client")
        if success:
            return True, " Client créé avec succès."
        else:
            return False, " Erreur lors de la création du client."

    def supprimer_client(self, client_id):
        """
        Supprime un utilisateur selon son ID.
        Retourne True si réussi, False sinon.
        """
        return self.bd.supprimer_utilisateur_par_id(client_id)

    def lister_clients(self):
        """
        Retourne la liste de tous les utilisateurs ayant le rôle 'client'.
        Utilisé pour l’affichage dans /clients.
        """
        return self.bd.lister_clients()

    def creer_notification(self, id_client, message):
        """
        Enregistre une notification pour un client (appelé côté admin).
        """
        self.bd.ajouter_notification(id_client, message)

    def marquer_notifications_comme_lues(self, id_client):
        """
        Marque toutes les notifications comme lues (appelé dans /mes_decodeurs).
        """
        self.bd.marquer_notifications_lues(id_client)

    def lister_notifications_non_lues(self, id_client):
        """
        Récupère toutes les notifications non lues pour un client (appelé via /api/notifications).
        """
        return self.bd.get_notifications_non_lues(id_client)