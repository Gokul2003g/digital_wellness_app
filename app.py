from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)

# Configure SQLite database
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
db_path = os.path.join(BASE_DIR, "wellness.db")
app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_path}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


class Assessment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120))
    age = db.Column(db.Integer)

    # Lifestyle
    sleep_hours = db.Column(db.Float)
    sleep_quality = db.Column(db.Integer)  # 1–5
    work_hours = db.Column(db.Float)
    work_type = db.Column(db.String(120))

    screen_time_hours = db.Column(db.Float)
    late_night_screen = db.Column(db.Boolean)

    # Self-reported
    self_reported_stress = db.Column(db.Integer)  # 1–10
    focus_pattern = db.Column(db.String(120))

    # Wearable metrics (neurotech-style)
    hrv = db.Column(db.Float)  # Heart rate variability
    skin_conductance = db.Column(db.Float)
    focus_level_sensor = db.Column(db.Float)
    fatigue_level = db.Column(db.Float)

    # Wearable pairing info
    device_name = db.Column(db.String(120))
    device_id = db.Column(db.String(120))
    is_paired = db.Column(db.Boolean)

    # Computed backend metrics
    mental_load_score = db.Column(db.Float)
    stress_index = db.Column(db.Float)
    focus_stability = db.Column(db.Float)
    fatigue_score = db.Column(db.Float)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)


def compute_scores(data):
    """
    data is a dict with raw fields.
    Simple heuristic formulas just for demo/assignment purposes.
    """
    sleep_hours = data.get("sleep_hours", 7)
    work_hours = data.get("work_hours", 8)
    screen_time_hours = data.get("screen_time_hours", 4)
    late_night_screen = 1 if data.get("late_night_screen") else 0
    self_stress = data.get("self_reported_stress", 5)
    hrv = data.get("hrv", 50)
    skin = data.get("skin_conductance", 5)
    focus_sensor = data.get("focus_level_sensor", 5)
    fatigue = data.get("fatigue_level", 5)
    sleep_quality = data.get("sleep_quality", 3)

    # Mental load: more work, more screen, less sleep => higher load
    mental_load = (
        work_hours * 2
        + screen_time_hours * 1.5
        + max(0, 8 - sleep_hours) * 2
        - (sleep_quality - 3) * 1.5
    )

    # Stress index: self-reported + physiological hints (low HRV, high skin conductance)
    stress_index = (
        self_stress * 5 + max(0, 70 - hrv) * 0.3 + skin * 1.2 + late_night_screen * 8
    )

    # Focus stability: sensor + sleep quality - distractions
    focus_stability = (
        focus_sensor * 10
        + sleep_quality * 2
        - screen_time_hours * 1.2
        - self_stress * 0.8
    )

    # Fatigue score: fatigue level + long work + poor sleep
    fatigue_score = fatigue * 5 + max(0, 8 - sleep_hours) * 2.5 + work_hours * 1.5

    # Normalize a bit (just for nicer numbers)
    mental_load = round(mental_load, 2)
    stress_index = round(stress_index, 2)
    focus_stability = round(focus_stability, 2)
    fatigue_score = round(fatigue_score, 2)

    return mental_load, stress_index, focus_stability, fatigue_score


@app.route("/")
def index():
    latest = Assessment.query.order_by(Assessment.created_at.desc()).first()
    return render_template("index.html", latest=latest)


@app.route("/assessment/new", methods=["GET", "POST"])
def new_assessment():
    if request.method == "POST":
        # Extract form data
        name = request.form.get("name")
        age = int(request.form.get("age") or 0)

        sleep_hours = float(request.form.get("sleep_hours") or 0)
        sleep_quality = int(request.form.get("sleep_quality") or 3)
        work_hours = float(request.form.get("work_hours") or 0)
        work_type = request.form.get("work_type")

        screen_time_hours = float(request.form.get("screen_time_hours") or 0)
        late_night_screen = request.form.get("late_night_screen") == "on"

        self_stress = int(request.form.get("self_reported_stress") or 5)
        focus_pattern = request.form.get("focus_pattern")

        hrv = float(request.form.get("hrv") or 0)
        skin = float(request.form.get("skin_conductance") or 0)
        focus_sensor = float(request.form.get("focus_level_sensor") or 0)
        fatigue = float(request.form.get("fatigue_level") or 0)

        device_name = request.form.get("device_name")
        device_id = request.form.get("device_id")
        is_paired = request.form.get("is_paired") == "on"

        raw_data = {
            "sleep_hours": sleep_hours,
            "work_hours": work_hours,
            "screen_time_hours": screen_time_hours,
            "late_night_screen": late_night_screen,
            "self_reported_stress": self_stress,
            "hrv": hrv,
            "skin_conductance": skin,
            "focus_level_sensor": focus_sensor,
            "fatigue_level": fatigue,
            "sleep_quality": sleep_quality,
        }

        mental_load, stress_index, focus_stability, fatigue_score = compute_scores(
            raw_data
        )

        record = Assessment(
            name=name,
            age=age,
            sleep_hours=sleep_hours,
            sleep_quality=sleep_quality,
            work_hours=work_hours,
            work_type=work_type,
            screen_time_hours=screen_time_hours,
            late_night_screen=late_night_screen,
            self_reported_stress=self_stress,
            focus_pattern=focus_pattern,
            hrv=hrv,
            skin_conductance=skin,
            focus_level_sensor=focus_sensor,
            fatigue_level=fatigue,
            device_name=device_name,
            device_id=device_id,
            is_paired=is_paired,
            mental_load_score=mental_load,
            stress_index=stress_index,
            focus_stability=focus_stability,
            fatigue_score=fatigue_score,
        )

        db.session.add(record)
        db.session.commit()

        return redirect(url_for("dashboard"))

    return render_template("assessment.html")


@app.route("/dashboard")
def dashboard():
    assessments = Assessment.query.order_by(Assessment.created_at.desc()).all()
    if not assessments:
        return render_template(
            "dashboard.html", assessments=[], summary=None, chart_data=None
        )

    latest = assessments[0]

    # Summary stats (average)
    count = len(assessments)
    avg_mental = sum(a.mental_load_score for a in assessments) / count
    avg_stress = sum(a.stress_index for a in assessments) / count
    avg_focus = sum(a.focus_stability for a in assessments) / count
    avg_fatigue = sum(a.fatigue_score for a in assessments) / count

    summary = {
        "avg_mental_load": round(avg_mental, 2),
        "avg_stress_index": round(avg_stress, 2),
        "avg_focus_stability": round(avg_focus, 2),
        "avg_fatigue_score": round(avg_fatigue, 2),
        "latest": latest,
    }

    # Chart data: stress index over time
    chart_data = {
        "labels": [a.created_at.strftime("%d-%b %H:%M") for a in reversed(assessments)],
        "stress_values": [a.stress_index for a in reversed(assessments)],
        "mental_values": [a.mental_load_score for a in reversed(assessments)],
    }

    return render_template(
        "dashboard.html",
        assessments=assessments,
        summary=summary,
        chart_data=chart_data,
    )


@app.route("/history")
def history():
    assessments = Assessment.query.order_by(Assessment.created_at.desc()).all()
    return render_template("history.html", assessments=assessments)


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
