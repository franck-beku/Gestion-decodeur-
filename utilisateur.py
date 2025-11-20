import hashlib  # Pour le hachage sécurisé des mots de passe

class Utilisateur:
    """
    Classe abstraite représentant un utilisateur (client ou admin).
    """

    def __init__(self, id, nom, email, mot_de_passe, role):
        """
        Initialise un utilisateur générique.

        :param id: Identifiant unique en base
        :param nom: Nom complet de l’utilisateur
        :param email: Adresse courriel utilisée pour se connecter
        :param mot_de_passe: Mot de passe haché (SHA-256)
        :param role: Rôle de l’utilisateur ('admin' ou 'client')
        """
        self.id = id
        self.nom = nom
        self.email = email
        self._mot_de_passe = mot_de_passe  # On garde le mot de passe protégé
        self.role = role

    def valider_mot_de_passe(self, mot_de_passe_saisi):
        """
        Compare le mot de passe saisi avec le mot de passe haché enregistré.
        Utilise SHA-256 pour sécuriser l’authentification.
        """
        hash_saisi = hashlib.sha256(mot_de_passe_saisi.encode()).hexdigest()
        return self._mot_de_passe == hash_saisi

    def __repr__(self):
        """
        Représentation textuelle pour le débogage.
        """
        return f"<Utilisateur {self.email} ({self.role})>"


class Client(Utilisateur):
    """
    Représente un utilisateur avec le rôle client.
    Il hérite de la classe Utilisateur.
    """
    def __init__(self, id, nom, email, mot_de_passe):
        super().__init__(id, nom, email, mot_de_passe, role="client")


class Administrateur(Utilisateur):
    """
    Représente un utilisateur avec le rôle administrateur.
    Il hérite de la classe Utilisateur.
    """
    def __init__(self, id, nom, email, mot_de_passe):
        super().__init__(id, nom, email, mot_de_passe, role="admin")
