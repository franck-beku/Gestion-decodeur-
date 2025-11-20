from flask import Blueprint, render_template, request, redirect, session, url_for, flash
from app.services.gestion_utilisateur import ServiceGestionUtilisateur
from app.services.gestion_decodeur import ServiceGestionDecodeur

# Création du blueprint pour centraliser toutes les routes
main = Blueprint('main', __name__)

# Initialisation des services métier
service_utilisateur = ServiceGestionUtilisateur()
service_decodeur = ServiceGestionDecodeur()


# =====================================================
#  PAGE D’ACCUEIL
# =====================================================
@main.route('/')
def home():
    return render_template('home.html')


# =====================================================
#  AUTHENTIFICATION
# =====================================================
@main.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        mot_de_passe = request.form.get('mot_de_passe')
        utilisateur = service_utilisateur.authentifier_utilisateur(email, mot_de_passe)

        if utilisateur:
            session['user_id'] = utilisateur.id
            session['nom'] = utilisateur.nom
            session['email'] = utilisateur.email
            session['role'] = utilisateur.role
            flash(f"Bienvenue {utilisateur.nom} !", "success")
            return redirect(url_for(f"main.dashboard_{utilisateur.role}"))
        else:
            flash("Identifiants invalides.", "danger")
    return render_template('login.html')


@main.route('/logout')
def logout():
    session.clear()
    flash("Déconnecté avec succès.", "info")
    return redirect(url_for('main.home'))


# =====================================================
#  DASHBOARDS
# =====================================================
@main.route('/dashboard_client')
def dashboard_client():
    if session.get('role') != "client":
        return redirect(url_for('main.login'))
    return render_template('dashboard.html', role='client')


@main.route('/dashboard_admin')
def dashboard_admin():
    if session.get('role') != "admin":
        return redirect(url_for('main.login'))
    return render_template('dashboard.html', role='admin')


# =====================================================
#  GESTION DES CLIENTS (ADMIN)
# =====================================================
@main.route('/clients')
def clients():
    if session.get('role') != "admin":
        return redirect(url_for('main.login'))
    clients = service_utilisateur.lister_clients()
    return render_template('clients.html', clients=clients)


@main.route('/creer_client', methods=['GET', 'POST'])
def creer_client():
    if session.get('role') != "admin":
        return redirect(url_for('main.login'))

    if request.method == 'POST':
        nom = request.form.get('nom')
        email = request.form.get('email')
        mot_de_passe = request.form.get('mot_de_passe')
        success, message = service_utilisateur.creer_client(nom, email, mot_de_passe)
        flash(message, "success" if success else "danger")
        return redirect(url_for('main.clients'))

    return render_template('creer_client.html')


@main.route('/supprimer_client/<int:client_id>', methods=['POST'])
def supprimer_client(client_id):
    if session.get('role') != "admin":
        return redirect(url_for('main.login'))

    success = service_utilisateur.supprimer_client(client_id)
    flash("Client supprimé." if success else "Erreur lors de la suppression.", "info")
    return redirect(url_for('main.clients'))


# =====================================================
#  ASSIGNER OU RETIRER DES DÉCODEURS
# =====================================================
@main.route('/assigner_decodeur/<int:client_id>', methods=['GET', 'POST'])
def assigner_decodeur(client_id):
    if session.get('role') != "admin":
        return redirect(url_for('main.login'))

    if request.method == 'POST':
        ip = request.form.get('adresse_ip')
        success, message = service_decodeur.assigner_decodeur_a_client(client_id, ip)
        flash(message, "success" if success else "danger")
        return redirect(url_for('main.clients'))

    decodeurs_dispo = service_decodeur.lister_decodeurs_disponibles()
    return render_template('assigner_decodeur.html', client_id=client_id, decodeurs=decodeurs_dispo)


@main.route('/retirer_decodeur/<ip>', methods=['POST'])
def retirer_decodeur(ip):
    if session.get('role') != "admin":
        return redirect(url_for('main.login'))

    id_client = request.form.get('id_client', type=int)
    success, message = service_decodeur.retirer_decodeur_du_client(ip, id_client)
    flash(message, "success" if success else "danger")
    return redirect(url_for('main.clients'))


# =====================================================
#  CHAÎNES TV — maintenant réservées à l'ADMIN
# =====================================================
@main.route('/ajouter_chaine/<ip>', methods=['POST'])
def ajouter_chaine(ip):
    if session.get('role') != "admin":
        return redirect(url_for('main.login'))

    nom_chaine = request.form.get('nom_chaine')
    success, message = service_decodeur.ajouter_chaine_a_decodeur(ip, nom_chaine)

    #  Créer une notification pour le client associé si l'action est un succès
    if success:
        id_client = service_decodeur.get_client_id_from_decodeur(ip)
        if id_client and service_decodeur.client_a_plusieurs_decodeurs(id_client):
            texte = f"Une chaîne « {nom_chaine} » a été ajoutée à votre décodeur {ip}."
            service_utilisateur.creer_notification(id_client, texte)

    flash(message, "success" if success else "danger")
    return redirect(url_for('main.actions_decodeur', ip=ip))


@main.route('/supprimer_chaine/<ip>/<nom_chaine>')
@main.route('/supprimer_chaine/<ip>/<nom_chaine>')
def supprimer_chaine(ip, nom_chaine):
    if session.get('role') != "admin":
        return redirect(url_for('main.login'))

    success, message = service_decodeur.retirer_chaine_du_decodeur(ip, nom_chaine)

    # 🔔 Notification pour le client concerné
    if success:
        id_client = service_decodeur.get_client_id_from_decodeur(ip)
        if id_client and service_decodeur.client_a_plusieurs_decodeurs(id_client):
            texte = f"La chaîne « {nom_chaine} » a été retirée de votre décodeur {ip}."
            service_utilisateur.creer_notification(id_client, texte)

    flash(message, "success" if success else "danger")
    return redirect(url_for('main.actions_decodeur', ip=ip))



# =====================================================
# 🛰 ACTIONS DÉCODEUR (REST + gestion chaînes)
# =====================================================
@main.route('/actions_decodeur/<ip>', methods=['GET', 'POST'])
def actions_decodeur(ip):
    if session.get('role') not in ["client", "admin"]:
        flash("Accès refusé. Connectez-vous d’abord.", "danger")
        return redirect(url_for('main.login'))

    if request.method == 'POST':
        action = request.form.get('action')
        if action == "info":
            return redirect(url_for('main.etat_decodeur', ip=ip))

        success, message = service_decodeur.executer_action_decodeur(ip, action, session['user_id'])

        #  Notification client : si action réussie, initiée par admin, et client a plusieurs décodeurs
        if success and session.get('role') == 'admin':
            id_client = service_decodeur.get_client_id_from_decodeur(ip)
            if id_client and service_decodeur.client_a_plusieurs_decodeurs(id_client):
                texte = f"Une action « {action} » a été effectuée par l'administrateur sur votre décodeur {ip}."
                service_utilisateur.creer_notification(id_client, texte)

        if success and action == "reset":
            flash(
                "Redémarrage en cours... Cela peut prendre entre 10 et 30 secondes. Patientez avant de consulter l'état.",
                "info-reset")
        else:
            flash(message, "success" if success else "danger")

        return redirect(url_for('main.actions_decodeur', ip=ip))
    # Ce return est manquant en cas de GET
    chaines = service_decodeur.lister_chaines_decodeur(ip)
    return render_template("actions_decodeur.html", ip=ip, chaines=chaines)  # ← à conserver à la fin

# =====================================================
#  ÉTAT D’UN DÉCODEUR
# =====================================================
@main.route('/etat_decodeur/<ip>')
def etat_decodeur(ip):
    if session.get('role') not in ["client", "admin"]:
        flash("Accès non autorisé.", "warning")
        return redirect(url_for('main.login'))

    decodeur, _ = service_decodeur.obtenir_etat_decodeur(ip, session['user_id'], session['role'])
    chaines = service_decodeur.lister_chaines_decodeur(ip)
    return render_template("etat_decodeur.html", decodeur=decodeur, chaines=chaines)


# =====================================================
#  DÉCODEURS DU CLIENT CONNECTÉ
# =====================================================
@main.route('/mes_decodeurs')
def mes_decodeurs():
    # Vérifie que l'utilisateur est bien un client
    if session.get('role') != "client":
        return redirect(url_for('main.login'))

    # Récupère la liste des décodeurs du client
    decodeurs = service_decodeur.lister_decodeurs_du_client(session['user_id'])

    # Contrainte métier : le client doit avoir AU MOINS 2 décodeurs pour consulter la page
    if len(decodeurs) < 2:
        flash("Vous devez posséder au moins deux décodeurs pour accéder à cette fonctionnalité.", "warning")
        return redirect(url_for('main.dashboard_client'))  # Ou vers 'main.home' si tu préfères

    # Si tout est correct, on affiche la page
    return render_template('mes_decodeurs.html', decodeurs=decodeurs)


# =====================================================
#  TOUS LES DÉCODEURS POUR ADMIN
# =====================================================
@main.route('/tous_decodeurs')
def tous_decodeurs():
    if session.get('role') != "admin":
        return redirect(url_for('main.login'))

    decodeurs = service_decodeur.lister_tous_les_decodeurs()
    clients = {c["id"]: c["nom"] for c in service_utilisateur.lister_clients()}
    return render_template('tous_decodeurs.html', decodeurs=decodeurs, clients=clients)

# =====================================================
#  API : Notifications non lues du client connecté
# =====================================================
from flask import jsonify

@main.route('/api/notifications')
def api_notifications():
    """
    Cette route retourne les notifications non lues du client connecté
    au format JSON. Utilisée pour afficher dynamiquement les alertes.
    """
    if "user_id" not in session:
        return jsonify([])

    id_client = session["user_id"]
    notifications = service_utilisateur.lister_notifications_non_lues(id_client)

    #  Conversion manuelle
    notifications_json = [
        {
            "id": n["id"],
            "message": n["message"],
            "date": n["date"].replace(" ", "T") + "Z" if n["date"] else ""

        }
        for n in notifications
    ]
    return jsonify(notifications_json)

@main.route('/api/notifications/lu', methods=['POST'])
def api_notifications_lues():
    """
    Marque toutes les notifications du client connecté comme lues.
    Appelée automatiquement après affichage.
    """
    if "user_id" not in session:
        return "", 204
    service_utilisateur.marquer_notifications_comme_lues(session["user_id"])
    return "", 204
