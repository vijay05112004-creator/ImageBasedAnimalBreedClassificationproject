from datetime import datetime

from werkzeug.security import check_password_hash, generate_password_hash

from extensions import db


class TimestampMixin:
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class User(db.Model, TimestampMixin):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(180), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(30), nullable=False, default="owner")
    aadhaar_number = db.Column(db.String(12), unique=True, nullable=True, index=True)
    mobile_number = db.Column(db.String(15), nullable=True)
    address = db.Column(db.Text, nullable=True)

    owned_animals = db.relationship("Animal", back_populates="owner", lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "role": self.role,
            "aadhaar_number": self.aadhaar_number,
            "mobile_number": self.mobile_number,
            "address": self.address,
        }


class Animal(db.Model, TimestampMixin):
    __tablename__ = "animals"

    animal_id = db.Column(db.String(40), primary_key=True)
    owner_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    species = db.Column(db.String(20), nullable=False)
    breed = db.Column(db.String(80), nullable=False)
    gender = db.Column(db.String(20), nullable=False)
    dob = db.Column(db.Date, nullable=True)
    color = db.Column(db.String(80), nullable=True)
    marks = db.Column(db.Text, nullable=True)
    image_path = db.Column(db.String(255), nullable=True)
    confidence_score = db.Column(db.Float, nullable=True)
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    district = db.Column(db.String(120), nullable=True)
    qr_code_path = db.Column(db.String(255), nullable=True)

    owner = db.relationship("User", back_populates="owned_animals")
    vaccinations = db.relationship("Vaccination", back_populates="animal", cascade="all, delete-orphan")
    breeding_as_female = db.relationship("BreedingRecord", foreign_keys="BreedingRecord.female_animal_id", back_populates="female_animal")
    health_reports = db.relationship("HealthReport", back_populates="animal", cascade="all, delete-orphan")
    timeline_events = db.relationship("TimelineEvent", back_populates="animal", cascade="all, delete-orphan", order_by="TimelineEvent.event_date")

    def to_dict(self, include_owner=True):
        data = {
            "animal_id": self.animal_id,
            "owner_id": self.owner_id,
            "species": self.species,
            "breed": self.breed,
            "gender": self.gender,
            "dob": self.dob.isoformat() if self.dob else None,
            "color": self.color,
            "marks": self.marks,
            "image_path": self.image_path,
            "confidence_score": self.confidence_score,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "district": self.district,
            "qr_code_path": self.qr_code_path,
            "created_at": self.created_at.isoformat(),
        }
        if include_owner and self.owner:
            data["owner"] = self.owner.to_dict()
        return data


class Vaccination(db.Model, TimestampMixin):
    __tablename__ = "vaccinations"

    id = db.Column(db.Integer, primary_key=True)
    animal_id = db.Column(db.String(40), db.ForeignKey("animals.animal_id"), nullable=False, index=True)
    vaccine_name = db.Column(db.String(120), nullable=False)
    vaccine_type = db.Column(db.String(80), nullable=False)
    date_administered = db.Column(db.Date, nullable=False)
    batch_number = db.Column(db.String(80), nullable=True)
    next_due_date = db.Column(db.Date, nullable=True, index=True)
    veterinarian = db.Column(db.String(120), nullable=True)
    notes = db.Column(db.Text, nullable=True)

    animal = db.relationship("Animal", back_populates="vaccinations")

    def to_dict(self):
        return {
            "id": self.id,
            "animal_id": self.animal_id,
            "vaccine_name": self.vaccine_name,
            "vaccine_type": self.vaccine_type,
            "date_administered": self.date_administered.isoformat(),
            "batch_number": self.batch_number,
            "next_due_date": self.next_due_date.isoformat() if self.next_due_date else None,
            "veterinarian": self.veterinarian,
            "notes": self.notes,
        }


class BreedingRecord(db.Model, TimestampMixin):
    __tablename__ = "breeding_records"

    id = db.Column(db.Integer, primary_key=True)
    female_animal_id = db.Column(db.String(40), db.ForeignKey("animals.animal_id"), nullable=False, index=True)
    male_animal_id = db.Column(db.String(40), db.ForeignKey("animals.animal_id"), nullable=True)
    breeding_date = db.Column(db.Date, nullable=False)
    method = db.Column(db.String(40), nullable=False)
    technician_name = db.Column(db.String(120), nullable=True)
    expected_delivery_date = db.Column(db.Date, nullable=True, index=True)
    ai_details = db.Column(db.Text, nullable=True)
    pregnancy_status = db.Column(db.String(40), default="pending")
    notes = db.Column(db.Text, nullable=True)

    female_animal = db.relationship("Animal", foreign_keys=[female_animal_id], back_populates="breeding_as_female")
    male_animal = db.relationship("Animal", foreign_keys=[male_animal_id])

    def to_dict(self):
        return {
            "id": self.id,
            "female_animal_id": self.female_animal_id,
            "male_animal_id": self.male_animal_id,
            "breeding_date": self.breeding_date.isoformat(),
            "method": self.method,
            "technician_name": self.technician_name,
            "expected_delivery_date": self.expected_delivery_date.isoformat() if self.expected_delivery_date else None,
            "ai_details": self.ai_details,
            "pregnancy_status": self.pregnancy_status,
            "notes": self.notes,
        }


class HealthReport(db.Model, TimestampMixin):
    __tablename__ = "health_reports"

    id = db.Column(db.Integer, primary_key=True)
    animal_id = db.Column(db.String(40), db.ForeignKey("animals.animal_id"), nullable=False, index=True)
    issue_type = db.Column(db.String(120), nullable=False)
    date_reported = db.Column(db.Date, nullable=False)
    symptoms = db.Column(db.Text, nullable=False)
    treatment_given = db.Column(db.Text, nullable=True)
    veterinarian = db.Column(db.String(120), nullable=True)
    recovery_status = db.Column(db.String(40), default="under_treatment")
    notes = db.Column(db.Text, nullable=True)

    animal = db.relationship("Animal", back_populates="health_reports")

    def to_dict(self):
        return {
            "id": self.id,
            "animal_id": self.animal_id,
            "issue_type": self.issue_type,
            "date_reported": self.date_reported.isoformat(),
            "symptoms": self.symptoms,
            "treatment_given": self.treatment_given,
            "veterinarian": self.veterinarian,
            "recovery_status": self.recovery_status,
            "notes": self.notes,
        }


class Scheme(db.Model, TimestampMixin):
    __tablename__ = "schemes"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(160), nullable=False)
    eligibility = db.Column(db.Text, nullable=False)
    amount = db.Column(db.String(80), nullable=True)
    breed_filter = db.Column(db.String(80), nullable=True)
    location_filter = db.Column(db.String(120), nullable=True)
    requires_vaccination = db.Column(db.Boolean, default=False)
    requires_ai_record = db.Column(db.Boolean, default=False)
    status = db.Column(db.String(40), default="active")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "eligibility": self.eligibility,
            "amount": self.amount,
            "breed_filter": self.breed_filter,
            "location_filter": self.location_filter,
            "requires_vaccination": self.requires_vaccination,
            "requires_ai_record": self.requires_ai_record,
            "status": self.status,
        }


class TimelineEvent(db.Model, TimestampMixin):
    __tablename__ = "timeline_events"

    id = db.Column(db.Integer, primary_key=True)
    animal_id = db.Column(db.String(40), db.ForeignKey("animals.animal_id"), nullable=False, index=True)
    event_type = db.Column(db.String(80), nullable=False)
    title = db.Column(db.String(160), nullable=False)
    description = db.Column(db.Text, nullable=True)
    event_date = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    source_id = db.Column(db.String(80), nullable=True)

    animal = db.relationship("Animal", back_populates="timeline_events")

    def to_dict(self):
        return {
            "id": self.id,
            "animal_id": self.animal_id,
            "event_type": self.event_type,
            "title": self.title,
            "description": self.description,
            "event_date": self.event_date.isoformat(),
            "source_id": self.source_id,
        }
