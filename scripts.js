// 1. Disparition automatique des alertes flash
document.addEventListener("DOMContentLoaded", () => {
    const alerts = document.querySelectorAll(".alert");
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.opacity = "0";
            alert.style.transition = "opacity 1s ease-out";
            setTimeout(() => alert.remove(), 1000);
        }, 4000);
    });
});

// 2. Focus automatique sur l'input email
document.addEventListener("DOMContentLoaded", () => {
    const emailInput = document.querySelector("input[type='email']");
    if (emailInput) emailInput.focus();
});

// 3. Confirmation avant suppression (formulaires avec onsubmit)
document.addEventListener("DOMContentLoaded", () => {
    const forms = document.querySelectorAll("form[onsubmit]");
    forms.forEach(form => {
        form.addEventListener("submit", (e) => {
            if (!confirm("Es-tu sûr de vouloir supprimer cet élément ?")) {
                e.preventDefault();
            }
        });
    });
});

// 4. Vérification mot de passe
document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("creer-client-form");
    const password = document.getElementById("mot_de_passe");
    const confirmPassword = document.getElementById("confirm_mot_de_passe");
    const errorMessage = document.getElementById("password-error");

    if (form) {
        form.addEventListener("submit", (e) => {
            if (password.value !== confirmPassword.value) {
                e.preventDefault();
                errorMessage.style.display = "block";
            } else {
                errorMessage.style.display = "none";
            }
        });
    }
});

// 5. Barre de recherche clients
document.addEventListener("DOMContentLoaded", () => {
    const searchInput = document.getElementById("searchClient");
    const table = document.getElementById("clientsTable");

    if (searchInput && table) {
        const rows = table.getElementsByTagName("tr");
        searchInput.addEventListener("keyup", () => {
            const filter = searchInput.value.toLowerCase();
            for (let i = 1; i < rows.length; i++) {
                const row = rows[i];
                const nom = row.cells[1]?.textContent.toLowerCase();
                const email = row.cells[2]?.textContent.toLowerCase();

                row.style.display = (nom.includes(filter) || email.includes(filter)) ? "" : "none";
            }
        });
    }
});

//  Fonction qui permet d'afficher ou masquer un mot de passe
function togglePassword(inputId, icon) {
    //  Récupère l'élément <input> correspondant au mot de passe à partir de son ID
    const input = document.getElementById(inputId);

    //  Si l'input est de type "password", on le change en texte pour afficher les caractères
    if (input.type === "password") {
        input.type = "text";           // Affiche le mot de passe
        icon.textContent = "🙈";       //  Change l’icône pour montrer que le mot de passe est visible
    } else {
        //  Sinon, on le remet en "password" pour masquer le texte
        input.type = "password";       //  Cache le mot de passe
        icon.textContent = "👁️";      //  Change l’icône pour indiquer que le mot de passe est masqué
    }
}

// 6. Notifications dynamiques du client
document.addEventListener("DOMContentLoaded", () => {
    const container = document.getElementById("notifications-container");
    if (!container) return;

    fetch("/api/notifications")
        .then(res => res.json())
        .then(data => {
            if (data.length > 0) {
                data.forEach(notification => {
                    console.log("🔔 Notification reçue :", notification); // Debug

                    if (!localStorage.getItem(`notif-${notification.id}`)) {
                        const div = document.createElement("div");
                        div.className = "alert dynamic";
                        div.setAttribute("role", "alert");

                        const texte = notification.message || "Message vide";

                        // Conversion robuste sans ajouter "Z"
                        const dateStr = notification.date ? notification.date.replace(" ", "T") : null;
                        const parsedDate = dateStr ? new Date(dateStr) : null;

                        const dateLocale = parsedDate && !isNaN(parsedDate)
                            ? parsedDate.toLocaleString('fr-CA', {
                                timeZone: 'America/Toronto',
                                year: 'numeric',
                                month: '2-digit',
                                day: '2-digit',
                                hour: '2-digit',
                                minute: '2-digit',
                                second: '2-digit'
                            })
                            : "(date invalide)";

                        const dateText = ` (${dateLocale})`;

                        div.textContent = `🔔 ${texte}${dateText}`;
                        container.appendChild(div);
                        localStorage.setItem(`notif-${notification.id}`, "shown");
                    }
                });

                fetch("/api/notifications/lu", { method: "POST" });
                setTimeout(() => container.innerHTML = "", 10000);
            }
        });
});
