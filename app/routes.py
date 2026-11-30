from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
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

from app.services.anonymization import generate_anonymous_numbers

main = Blueprint("main", __name__)


@main.route("/")
def index():
    return render_template("index.html")


@main.route("/participants", methods=["GET", "POST"])
def participants():

    if request.method == "POST":
        name = request.form.get("name", "")

        try:
            add_participant(name)
            flash("Participant ajouté avec succès.", "success")
        except ValueError as error:
            flash(str(error), "error")

        return redirect(url_for("main.participants"))

    participants_list = load_participants()

    return render_template(
        "participants.html",
        participants=participants_list
    )


@main.route("/participants/import", methods=["POST"])
def import_csv():

    uploaded_file = request.files.get("file")

    if not uploaded_file or not uploaded_file.filename:
        flash("Veuillez sélectionner un fichier.", "error")
        return redirect(url_for("main.participants"))

    if not uploaded_file.filename.lower().endswith(".csv"):
        flash("Veuillez importer un fichier CSV.", "error")
        return redirect(url_for("main.participants"))

    try:
        content = uploaded_file.read().decode("utf-8-sig")
        added = import_participants(content)
        flash(f"{added} participant(s) importé(s).", "success")

    except (ValueError, UnicodeDecodeError) as error:
        flash(str(error), "error")

    return redirect(url_for("main.participants"))


@main.route("/participants/delete/<name>", methods=["POST"])
def delete_participant(name):

    try:
        remove_participant(name)
        flash("Participant supprimé.", "success")
    except ValueError as error:
        flash(str(error), "error")

    return redirect(url_for("main.participants"))


@main.route("/draw", methods=["POST"])
def draw():

    participants_list = load_participants()

    try:
        results = generate_draw(participants_list)

        correspondence = generate_anonymous_numbers(
            participants_list
        )

        save_draw(results, correspondence)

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
