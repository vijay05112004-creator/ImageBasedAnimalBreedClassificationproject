import os
from datetime import date, datetime, timedelta

import qrcode
from flask import current_app
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from extensions import db
from models import Animal, BreedingRecord, HealthReport, Scheme, TimelineEvent, Vaccination


DEFAULT_DASHBOARD_STATS = {
    "animals": 0,
    "vaccinations": 0,
    "healthRecords": 0,
    "breeding": 0,
    "owners": 0,
    "total_animals": 0,
    "total_owners": 0,
    "total_cattle_breeds": 0,
    "total_buffalo_breeds": 0,
}


def parse_date(value):
    if not value:
        return None
    if isinstance(value, date):
        return value
    return datetime.strptime(value, "%Y-%m-%d").date()


def add_timeline_event(animal_id, event_type, title, description=None, event_date=None, source_id=None):
    event = TimelineEvent(
        animal_id=animal_id,
        event_type=event_type,
        title=title,
        description=description,
        event_date=event_date or datetime.utcnow(),
        source_id=str(source_id) if source_id else None,
    )
    db.session.add(event)
    return event


def generate_animal_qr(animal):
    folder = current_app.config["QR_FOLDER"]
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, f"{animal.animal_id}.png")
    payload = {
        "animal_id": animal.animal_id,
        "breed": animal.breed,
        "species": animal.species,
        "owner": animal.owner.name if animal.owner else None,
    }
    img = qrcode.make(str(payload))
    img.save(path)
    animal.qr_code_path = path
    return path


def recommend_schemes(animal):
    vaccinated = Vaccination.query.filter_by(animal_id=animal.animal_id).first() is not None
    ai_recorded = BreedingRecord.query.filter_by(female_animal_id=animal.animal_id, method="Artificial Insemination").first() is not None
    schemes = Scheme.query.filter_by(status="active").all()
    recommendations = []
    for scheme in schemes:
        breed_ok = not scheme.breed_filter or scheme.breed_filter.lower() == animal.breed.lower()
        location_ok = not scheme.location_filter or scheme.location_filter.lower() == (animal.district or "").lower()
        vaccination_ok = not scheme.requires_vaccination or vaccinated
        ai_ok = not scheme.requires_ai_record or ai_recorded
        eligible = breed_ok and location_ok and vaccination_ok and ai_ok
        item = scheme.to_dict()
        item["eligible"] = eligible
        item["reason"] = "Eligible" if eligible else "Missing one or more breed, location, vaccination, or AI criteria"
        recommendations.append(item)
    return recommendations


def reminder_payload(days=14):
    today = date.today()
    end = today + timedelta(days=days)
    vaccinations = Vaccination.query.filter(Vaccination.next_due_date.between(today, end)).all()
    deliveries = BreedingRecord.query.filter(BreedingRecord.expected_delivery_date.between(today, end)).all()
    return {
        "vaccinations": [item.to_dict() for item in vaccinations],
        "deliveries": [item.to_dict() for item in deliveries],
    }


def generate_passport_pdf(animal):
    folder = current_app.config["REPORT_FOLDER"]
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, f"{animal.animal_id}_passport.pdf")
    pdf = canvas.Canvas(path, pagesize=A4)
    pdf.setTitle(f"Animal Digital Passport - {animal.animal_id}")
    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(50, 800, "Animal Digital Passport")
    pdf.setFont("Helvetica", 11)
    lines = [
        f"Animal ID: {animal.animal_id}",
        f"Species: {animal.species}",
        f"Breed: {animal.breed}",
        f"Gender: {animal.gender}",
        f"DOB: {animal.dob.isoformat() if animal.dob else 'N/A'}",
        f"Owner: {animal.owner.name if animal.owner else 'N/A'}",
        f"Mobile: {animal.owner.mobile_number if animal.owner else 'N/A'}",
        f"District: {animal.district or 'N/A'}",
        f"AI Confidence: {animal.confidence_score or 0:.2f}%",
    ]
    y = 760
    for line in lines:
        pdf.drawString(50, y, line)
        y -= 22
    pdf.showPage()
    pdf.save()
    return path
