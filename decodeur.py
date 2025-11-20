class Decodeur:
    """
    Représente un décodeur dans le système.
    Chaque décodeur peut être assigné à un client (via client_id)
    et peut avoir une liste de chaînes associées.
    """

    def __init__(self, id, adresse_ip, client_id=None, chaines=None):
        """
        Initialise un objet Décodeur.

        :param id: Identifiant unique du décodeur (clé primaire en base)
        :param adresse_ip: Adresse IP unique du décodeur (ex: 127.0.10.1)
        :param client_id: ID du client auquel le décodeur est assigné (nullable)
        :param chaines: Liste des chaînes associées (optionnelle)
        """
        self.id = id
        self.adresse_ip = adresse_ip
        self.client_id = client_id
        self.chaines = chaines if chaines is not None else []

    def ajouter_chaine(self, nom_chaine):
        """
        Ajoute une chaîne à la liste locale (non en base).
        """
        if nom_chaine not in self.chaines:
            self.chaines.append(nom_chaine)

    def retirer_chaine(self, nom_chaine):
        """
        Retire une chaîne de la liste locale (non en base).
        """
        if nom_chaine in self.chaines:
            self.chaines.remove(nom_chaine)

    def __repr__(self):
        """
        Retourne une représentation textuelle utile pour le debug.
        """
        return f"<Décodeur {self.adresse_ip} (client_id={self.client_id})>"
