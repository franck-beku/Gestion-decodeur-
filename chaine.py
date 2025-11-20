class Chaine:
    """
    Représente une chaîne de télévision associée à un décodeur.
    Chaque chaîne est liée à une adresse IP de décodeur.
    """

    def __init__(self, id, adresse_ip, nom_chaine):
        """
        Initialise une nouvelle instance de chaîne.

        :param id: Identifiant unique de la chaîne (clé primaire en BD)
        :param adresse_ip: Adresse IP du décodeur auquel est liée la chaîne
        :param nom_chaine: Nom de la chaîne télévisuelle
        """
        self.id = id
        self.adresse_ip = adresse_ip
        self.nom_chaine = nom_chaine

    def __repr__(self):
        """
        Affiche une représentation textuelle utile pour le debug.
        """
        return f"<Chaine {self.nom_chaine} liée à {self.adresse_ip}>"
