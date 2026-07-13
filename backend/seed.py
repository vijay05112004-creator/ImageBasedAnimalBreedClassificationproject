from datetime import date, timedelta

from extensions import db
from models import Animal, BreedingRecord, HealthReport, Scheme, TimelineEvent, User, Vaccination


DEFAULT_SCHEMES = [
    ("National Dairy Development Programme", "Dairy farmers with registered animals and traceable production records", "Variable grant"),
    ("Pashu Kisan Credit Card", "Animal owner with registered cattle or buffalo and verified identity", "Credit based on herd size"),
    ("Vaccination Support Scheme", "Animals with due or completed vaccination records", "Free or subsidized vaccines"),
    ("Artificial Insemination Subsidy", "Female animals with AI breeding record", "Subsidized AI services"),
    ("Fodder Development Scheme", "Owners in eligible fodder-scarce districts", "Seed kits and fodder support"),
]

DEFAULT_USERS = [
    {
        "name": "Demo Administrator",
        "email": "admin@test.com",
        "password": "123456",
        "role": "admin",
        "mobile_number": "9000000101",
        "address": "Demo Admin Office",
    },
    {
        "name": "Demo Owner",
        "email": "owner@test.com",
        "password": "123456",
        "role": "owner",
        "aadhaar_number": "111122223333",
        "mobile_number": "9000000102",
        "address": "Demo Village",
    },
    {
        "name": "Animal Breed Classifier Administrator",
        "email": "admin@sih.com",
        "password": "admin123",
        "role": "admin",
        "mobile_number": "9000000001",
        "address": "Animal Breed Classifier Management",
    },
    {
        "name": "Test Field Worker",
        "email": "flw@sih.com",
        "password": "flw12345",
        "role": "flw",
        "mobile_number": "9000000002",
        "address": "Test District",
    },
    {
        "name": "Test Animal Owner",
        "email": "owner@sih.com",
        "password": "owner123",
        "role": "owner",
        "aadhaar_number": "123456789012",
        "mobile_number": "9000000003",
        "address": "Test Village",
    },
]


def seed_default_schemes():
    for name, eligibility, amount in DEFAULT_SCHEMES:
        if not Scheme.query.filter_by(name=name).first():
            db.session.add(Scheme(name=name, eligibility=eligibility, amount=amount))
    db.session.commit()


def seed_default_users():
    for item in DEFAULT_USERS:
        existing_user = User.query.filter_by(email=item["email"]).first()
        if existing_user:
            if item["email"] == "admin@sih.com" and not existing_user.check_password(item["password"]):
                existing_user.set_password(item["password"])
            continue
        user = User(
            name=item["name"],
            email=item["email"],
            role=item["role"],
            aadhaar_number=item.get("aadhaar_number"),
            mobile_number=item.get("mobile_number"),
            address=item.get("address"),
        )
        user.set_password(item["password"])
        db.session.add(user)
    db.session.commit()


def seed_demo_livestock_data():
    owner = User.query.filter_by(email="owner@test.com").first()
    if not owner:
        return

    animals = [
        {
            "animal_id": "DEMO-COW-001",
            "species": "Cow",
            "breed": "Gir",
            "gender": "Female",
            "dob": date.today() - timedelta(days=900),
            "color": "Reddish brown",
            "marks": "White forehead patch",
            "district": "Anand",
            "latitude": 22.5645,
            "longitude": 72.9289,
            "confidence_score": 92.5,
        },
        {
            "animal_id": "DEMO-BUF-001",
            "species": "Buffalo",
            "breed": "Murrah",
            "gender": "Female",
            "dob": date.today() - timedelta(days=1200),
            "color": "Black",
            "marks": "Curled horns",
            "district": "Hisar",
            "latitude": 29.1492,
            "longitude": 75.7217,
            "confidence_score": 89.0,
        },
    ]

    for item in animals:
        if not Animal.query.get(item["animal_id"]):
            db.session.add(Animal(owner_id=owner.id, **item))
    db.session.commit()

    if not Vaccination.query.first():
        db.session.add(Vaccination(
            animal_id="DEMO-COW-001",
            vaccine_name="FMD Vaccine",
            vaccine_type="FMD",
            date_administered=date.today() - timedelta(days=30),
            next_due_date=date.today() + timedelta(days=150),
            veterinarian="Demo Vet",
            notes="Routine vaccination",
        ))

    if not HealthReport.query.first():
        db.session.add(HealthReport(
            animal_id="DEMO-COW-001",
            issue_type="Routine Checkup",
            date_reported=date.today() - timedelta(days=10),
            symptoms="No visible symptoms",
            treatment_given="Mineral supplement advised",
            veterinarian="Demo Vet",
            recovery_status="recovered",
            notes="Healthy animal",
        ))

    if not BreedingRecord.query.first():
        db.session.add(BreedingRecord(
            female_animal_id="DEMO-COW-001",
            breeding_date=date.today() - timedelta(days=60),
            method="Artificial Insemination",
            technician_name="Demo Technician",
            expected_delivery_date=date.today() + timedelta(days=220),
            ai_details="Demo semen straw record",
            pregnancy_status="pregnant",
            notes="Follow-up scheduled",
        ))

    if not TimelineEvent.query.first():
        db.session.add(TimelineEvent(
            animal_id="DEMO-COW-001",
            event_type="registration",
            title="Demo Animal Registered",
            description="Seeded demo animal for local testing",
        ))

    db.session.commit()


def seed_database():
    seed_default_users()
    seed_default_schemes()
    seed_demo_livestock_data()
