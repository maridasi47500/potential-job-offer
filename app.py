from flask import Flask, render_template_string, request, render_template
from flask_sqlalchemy import SQLAlchemy
import sqlite3

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///jobs.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)
def get_job_offers():
    conn = sqlite3.connect("./instance/jobs.db")
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT id, title, source FROM job_offer").fetchall()
    conn.close()
    return rows
def get_job_offer(jobid):
    conn = sqlite3.connect("./instance/jobs.db")
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT s.name as sectorname, c.name as cityname, j.id, j.title, j.source FROM job_offer j left join city c on c.id = j.city_id left join sector s on s.id = j.sector_id where j.id = ?", (jobid,)).fetchone()
    conn.close()
    return rows

# --- Modèles de base ---

class City(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    region = db.Column(db.String(120), nullable=False)  # ex: "Guyane"
    sectors = db.relationship("Sector", backref="city", lazy=True)
    job_offers = db.relationship("JobOffer", backref="city", lazy=True)


class Sector(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)  # ex: "Informatique"
    city_id = db.Column(db.Integer, db.ForeignKey("city.id"), nullable=False)
    job_offers = db.relationship("JobOffer", backref="sector", lazy=True)
    skills = db.relationship("Skill", secondary="sector_skill", backref="sectors")


class JobOffer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    source = db.Column(db.String(120), nullable=False)  # ex: "Indeed", "Job Leads (marché)"
    city_id = db.Column(db.Integer, db.ForeignKey("city.id"), nullable=False)
    sector_id = db.Column(db.Integer, db.ForeignKey("sector.id"), nullable=False)
    skills = db.relationship("Skill", secondary="joboffer_skill", backref="job_offers")


class Skill(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)  # ex: "Python", "Gestion de projet"
class JobOfferSkill(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    skill_id = db.Column(db.Integer, db.ForeignKey("skill.id"), nullable=False)
    job_offer_id = db.Column(db.Integer, db.ForeignKey("job_offer.id"), nullable=False)
    skill = db.relationship("Skill")  # ← IMPORTANT



class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    city_id = db.Column(db.Integer, db.ForeignKey("city.id"), nullable=True)
    city = db.relationship("City", backref="users")
    skills = db.relationship("Skill", secondary="user_skill", backref="users")
    qualities = db.relationship("UserQualityChoice", backref="user", lazy=True)


# --- Qualités opposées (mindset) ---

class QualityPair(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    label = db.Column(db.String(200), nullable=False)  # ex: "Confiance en soi / Surconfiance"
    option_a = db.Column(db.String(120), nullable=False)  # ex: "Confiance en soi"
    option_b = db.Column(db.String(120), nullable=False)  # ex: "Surconfiance"


class UserQualityChoice(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    qualitypair_id = db.Column(db.Integer, db.ForeignKey("quality_pair.id"), nullable=False)
    job_offer_id = db.Column(db.Integer, db.ForeignKey("job_offer.id"), nullable=False)
    chosen_option = db.Column(db.String(1), nullable=False)  # "A" ou "B"
    quality_pair = db.relationship("QualityPair")
    job_offer = db.relationship("JobOffer")


# --- Tables d’association ---

user_skill = db.Table(
    "user_skill",
    db.Column("user_id", db.Integer, db.ForeignKey("user.id"), primary_key=True),
    db.Column("skill_id", db.Integer, db.ForeignKey("skill.id"), primary_key=True),
)

joboffer_skill = db.Table(
    "joboffer_skill",
    db.Column("joboffer_id", db.Integer, db.ForeignKey("job_offer.id"), primary_key=True),
    db.Column("skill_id", db.Integer, db.ForeignKey("skill.id"), primary_key=True),
)

sector_skill = db.Table(
    "sector_skill",
    db.Column("sector_id", db.Integer, db.ForeignKey("sector.id"), primary_key=True),
    db.Column("skill_id", db.Integer, db.ForeignKey("skill.id"), primary_key=True),
)

def user_quality_choices(user_id, job_id):
    return (
        UserQualityChoice.query
        .filter_by(user_id=user_id, job_offer_id=job_id)
        .join(QualityPair)
        .all()
    )


# --- Route simple : choisir entre 2 qualités opposées pour un user sur une offre ---

@app.route("/job/<int:job_id>/user/<int:user_id>/mindset", methods=["GET", "POST"])
def choose_mindset(job_id, user_id):
    offers = get_job_offers()
    user = User.query.get_or_404(user_id)
    job = JobOffer.query.get_or_404(job_id)
    pairs = QualityPair.query.all()

    if request.method == "POST":
        for pair in pairs:
            choice = request.form.get(f"pair_{pair.id}")
            if choice in ("A", "B"):
                existing = UserQualityChoice.query.filter_by(
                    user_id=user.id, qualitypair_id=pair.id, job_offer_id=job_id
                ).first()
                if not existing:
                    existing = UserQualityChoice(
                        user_id=user.id, qualitypair_id=pair.id, job_offer_id=job_id
                    )
                existing.chosen_option = choice
                db.session.add(existing)
        db.session.commit()
    choices = user_quality_choices(user_id, job_id)

    template = """
<a href="/">welcome</a>

    <h1>Mindset pour {{ user.name }} sur l'offre "{{ job.title }}"</h1>
    <form method="post">
      {% for pair in pairs %}
        <div>
          <strong>{{ pair.label }}</strong><br>
          <label>
            <input type="radio" name="pair_{{ pair.id }}" value="A">
            {{ pair.option_a }}
          </label>
          <label>
            <input type="radio" name="pair_{{ pair.id }}" value="B">
            {{ pair.option_b }}
          </label>
        </div>
        <hr>
      {% endfor %}
      <button type="submit">Enregistrer</button>
        <h2>Mon choix /mon mindset pour ce job</h2>

        <ul>
        {% for choix in choices %}
            <li>
                    {{ choix.quality_pair.option_a }} - 
                    {{ choix.quality_pair.option_b }} - 
                    chosen option : {{ choix.chosen_option }}
            </li>
        {% endfor %}
    </form>
        <p>Sources / bases de données d'emploi (comme des mindsets associés à des lieux) :</p>
        <ul>
        {% for src in sources %}
            <li>
                <!-- Ici, href="#" est un placeholder : tu peux mettre une vraie URL ou une autre route Flask -->
                <a href="#">{{ src }}</a>
            </li>
        {% endfor %}
        </ul>
        <h2>Liens accessibles selon la base SQL</h2>

        <ul>
        {% for offer in offers %}
            <li>
                <a href="/job/{{ offer.id }}/details">
                    {{ offer.title }} — {{ offer.source }}
                </a>
            </li>
        {% endfor %}
    """
    SOURCES = [
        "Job Leads (rue, marché)",
        "Indeed",
        "Job Rapido (restauration)",
        "Jooble (base de données jobs)",
        "Adecco",
        "Stages Emplois",
        "MeteoJob",
        "Adzuna",
        "Job Interim Guyane",
        "Artus",
        "LHH",
        "Fiderim",
        "Jobb Interim",
        "Placidom",
        "Fomat Guyane",
        "Cyphoma",
        "Radio Job & Musik",
    ]
    return render_template_string(template, user=user, job=job, pairs=pairs, sources=SOURCES, offers=offers, choices=choices)
@app.route("/", methods=["GET", "POST"])
def hello():
    offers = get_job_offers()
    return render_template("hello.html", offers=offers)
@app.route("/job/<int:job_id>/details")
def job_details(job_id):
    offer = get_job_offer(job_id)
    skills = JobOfferSkill.query.filter_by(job_offer_id=job_id).all()
    return render_template("joboffer.html", offer=offer, skills=skills)



if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)

