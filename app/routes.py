from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session
)

from app.services.participants import (
    load_participants,
    add_participant,
    remove_participant,
    import_participants
)

from app.services.draw import (
    generate_draw,
    save_draw,
    load_draw
)

from app.services.restrictions import (
    load_restrictions,
    add_restriction,
    remove_restriction
)

from app.services.anonymization import generate_anonymous_numbers

from functools import wraps

from app.services.auth import authenticate

from app.services.distribution import generate_access_tokens, get_gift_for_token, distribute_by_email

from app.services.restrictions import load_restrictions

main = Blueprint("main", __name__)


@main.route("/")
def index():
    return render_template("index.html")

def admin_required(function):

    @wraps(function)
    def decorated_function(*args, **kwargs):

        if not session.get("admin_logged_in"):
            flash("Connexion administrateur requise.", "error")
            return redirect(url_for("main.login"))

        return function(*args, **kwargs)

    return decorated_function

@main.route("/participants", methods=["GET", "POST"])
@admin_required
def participants_page():

    if request.method == "POST":

        prenom = request.form.get("prenom")
        email = request.form.get("email")

        try:
            add_participant(prenom, email)
            flash("Participant ajouté !", "success")

        except ValueError as error:
            flash(str(error), "error")

        return redirect(url_for("main.participants_page"))

    participants = load_participants()

    return render_template(
        "participants.html",
        participants=participants
    )


@main.route("/participants/import", methods=["POST"])
@admin_required
def import_csv():

    uploaded_file = request.files.get("file")

    if not uploaded_file or not uploaded_file.filename:
        flash("Veuillez sélectionner un fichier.", "error")
        return redirect(url_for("main.participants_page"))

    if not uploaded_file.filename.lower().endswith(".csv"):
        flash("Veuillez importer un fichier CSV.", "error")
        return redirect(url_for("main.participants_page"))

    try:
        content = uploaded_file.read().decode("utf-8-sig")
        added = import_participants(content)
        flash(f"{added} participant(s) importé(s).", "success")

    except (ValueError, UnicodeDecodeError) as error:
        flash(str(error), "error")

    return redirect(url_for("main.participants_page"))


@main.route("/participants/delete/<name>", methods=["POST"])
@admin_required
def delete_participant(name):

    try:
        remove_participant(name)
        flash("Participant supprimé.", "success")
    except ValueError as error:
        flash(str(error), "error")

    return redirect(url_for("main.participants_page"))


@main.route("/draw", methods=["POST"])
@admin_required
def draw():

    participants_list = load_participants()

    participants_names = [
        participant["prenom"]
        for participant in participants_list
    ]

    restrictions = load_restrictions()

    try:
        results = generate_draw(
            participants_names,
            restrictions
        )

        correspondence = generate_anonymous_numbers(
            participants_names
        )

        access_tokens = generate_access_tokens(
            participants_names
        )

        save_draw(results, correspondence, access_tokens)

        flash(
            "Le tirage anonymisé a été généré avec succès !",
            "success"
        )

    except ValueError as error:
        flash(str(error), "error")

    return redirect(url_for("main.results"))


@main.route("/results")
def results():

    draw_data = load_draw()

    return render_template(
        "results.html",
        results=draw_data.get("anonymous_results")
        if draw_data else None
    )

@main.route("/login", methods=["GET", "POST"])
def login():

    if session.get("admin_logged_in"):
        return redirect(url_for("main.admin_dashboard"))

    if request.method == "POST":

        username = request.form.get("username", "")
        password = request.form.get("password", "")

        if authenticate(username, password):

            session.clear()
            session["admin_logged_in"] = True

            return redirect(url_for("main.admin_dashboard"))

        flash("Identifiants incorrects.", "error")

    return render_template("login.html")


@main.route("/logout", methods=["POST"])
def logout():

    session.clear()

    flash("Vous avez été déconnecté.", "success")

    return redirect(url_for("main.index"))


@main.route("/admin")
@admin_required
def admin_dashboard():

    participants_list = load_participants()
    draw_data = load_draw()

    return render_template(
        "admin.html",
        participants=participants_list,
        draw_exists=draw_data is not None
    )

@main.route("/admin/results")
@admin_required
def admin_results():

    draw_data = load_draw()

    if not draw_data:
        flash("Aucun tirage disponible.", "error")
        return redirect(url_for("main.admin_dashboard"))

    return render_template(
        "admin_results.html",
        results=draw_data.get("results", {}),
        correspondence=draw_data.get("correspondence", {}),
        anonymous_results=draw_data.get("anonymous_results", {})
    )

@main.route("/gift/<token>")
def individual_result(token):

    draw_data = load_draw()

    giver = draw_data.get("access_tokens", {}).get(token)

    if giver is None:
        return render_template(
            "gift.html",
            giver=None,
            recipient=None
        )

    recipient = get_gift_for_token(
        draw_data,
        token
    )

    return render_template(
        "gift.html",
        giver=giver,
        recipient=recipient
    )

@main.route("/admin/distribution")
@admin_required
def admin_distribution():
    draw_data = load_draw()

    if not draw_data:
        flash("Aucun tirage n'a été effectué.", "error")
        return redirect(url_for("main.admin"))

    access_tokens = draw_data.get("access_tokens", {})

    links = []

    for token, giver in access_tokens.items():
        links.append({
            "name": giver,
            "url": url_for(
                "main.individual_result",
                token=token,
                _external=True
            )
        })

    return render_template(
        "admin_distribution.html",
        links=links
    )

@main.route("/admin/distribution/email", methods=["POST"])
@admin_required
def distribute_email():

    draw_data = load_draw()
    participants = load_participants()

    if not draw_data:
        flash("Aucun tirage disponible.", "error")
        return redirect(url_for("main.admin"))

    statuses = distribute_by_email(
        draw_data,
        participants
    )

    sent = sum(
        status["status"] == "sent"
        for status in statuses
    )

    missing_email = sum(
        status["status"] == "missing_email"
        for status in statuses
    )

    errors = sum(
        status["status"] == "error"
        for status in statuses
    )

    flash(
        f"{sent} e-mail(s) envoyé(s), "
        f"{missing_email} participant(s) sans adresse e-mail, "
        f"{errors} erreur(s).",
        "success" if errors == 0 and missing_email == 0 else "warning"
    )

    return render_template(
        "admin_distribution_status.html",
        statuses=statuses,
        sent=sent,
        missing_email=missing_email,
        errors=errors,
        total=len(statuses)
    )

@main.route("/admin/restrictions")
@admin_required
def admin_restrictions():

    participants = load_participants()
    restrictions = load_restrictions()

    return render_template(
        "admin_restrictions.html",
        participants=participants,
        restrictions=restrictions
    )

@main.route("/admin/restrictions/add", methods=["POST"])
@admin_required
def admin_add_restriction():

    giver = request.form.get("giver", "").strip()
    forbidden = request.form.get("forbidden", "").strip()

    try:
        add_restriction(giver, forbidden)
        flash("Restriction ajoutée avec succès !", "success")

    except ValueError as error:
        flash(str(error), "error")

    return redirect(url_for("main.admin_restrictions"))

@main.route("/admin/restrictions/delete", methods=["POST"])
@admin_required
def admin_delete_restriction():

    giver = request.form.get("giver", "")
    forbidden = request.form.get("forbidden", "")

    if remove_restriction(giver, forbidden):
        flash("Restriction supprimée.", "success")
    else:
        flash("Restriction introuvable.", "error")

    return redirect(url_for("main.admin_restrictions"))