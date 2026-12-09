from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Owner(db.Model):
    __tablename__ = 'owners'
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(200), nullable=False)
    phone = db.Column(db.String(30), nullable=False)
    email = db.Column(db.String(150))
    photo = db.Column(db.String(255))
    password_hash = db.Column(db.String(255)) 
    pets = db.relationship('Pet', backref='owner', cascade='all, delete-orphan')

    def to_dict(self):
        return {'id': self.id, 'full_name': self.full_name,
                'phone': self.phone, 'email': self.email, 'photo': self.photo}

class Pet(db.Model):
    __tablename__ = 'pets'
    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.Integer, db.ForeignKey('owners.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    species = db.Column(db.String(50), nullable=False)
    breed = db.Column(db.String(100))
    birth_date = db.Column(db.String(20))
    photo = db.Column(db.String(255))
    medical_info = db.Column(db.Text)

    def to_dict(self):
        return {'id': self.id, 'owner_id': self.owner_id, 'name': self.name,
                'species': self.species, 'breed': self.breed,
                'birth_date': self.birth_date, 'photo': self.photo,
                'medical_info': self.medical_info,
                'owner_name': self.owner.full_name if self.owner else None}

class Appointment(db.Model):
    __tablename__ = 'appointments'
    id = db.Column(db.Integer, primary_key=True)
    pet_id = db.Column(db.Integer, db.ForeignKey('pets.id'), nullable=False)
    scheduled_at = db.Column(db.String(30), nullable=False)
    status = db.Column(db.String(20), nullable=False, default='scheduled')
    reason = db.Column(db.Text)
    reschedule_reason = db.Column(db.Text)
    created_at = db.Column(db.String(30))
    notes = db.Column(db.Text)
    pet = db.relationship('Pet', backref='appointments')

    def to_dict(self):
        return {
            'id': self.id, 'pet_id': self.pet_id,
            'pet_name': self.pet.name if self.pet else None,
            'owner_name': self.pet.owner.full_name if self.pet and self.pet.owner else None,
            'scheduled_at': self.scheduled_at, 'status': self.status,
            'reason': self.reason, 'reschedule_reason': self.reschedule_reason,
            'notes': self.notes
        }
    
class Staff(db.Model):
    __tablename__ = 'staff'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(200), nullable=False)