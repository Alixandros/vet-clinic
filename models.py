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
    cart_items = db.relationship('CartItem', backref='owner', cascade='all, delete-orphan')

    def to_dict(self):
        return {'id': self.id, 'full_name': self.full_name, 'phone': self.phone, 'email': self.email}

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
        return {'id': self.id, 'name': self.name, 'species': self.species}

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
        return {'id': self.id, 'status': self.status}

class Staff(db.Model):
    __tablename__ = 'staff'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), default='vet')

class Vaccination(db.Model):
    __tablename__ = 'vaccinations'
    id = db.Column(db.Integer, primary_key=True)
    pet_id = db.Column(db.Integer, db.ForeignKey('pets.id'), nullable=False)
    vaccine_name = db.Column(db.String(200), nullable=False)
    vaccinated_at = db.Column(db.String(30), nullable=False)
    doctor = db.Column(db.String(200))
    notes = db.Column(db.Text)
    created_at = db.Column(db.String(30))

    pet = db.relationship('Pet', backref=db.backref('vaccinations', cascade='all, delete-orphan'))

class Medicine(db.Model):
    __tablename__ = 'medicines'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    purpose = db.Column(db.String(200))          
    description = db.Column(db.Text)            
    price = db.Column(db.Float, nullable=False, default=0)
    photo = db.Column(db.String(255))            
    in_stock = db.Column(db.Boolean, default=True)

    cart_items = db.relationship('CartItem', backref='medicine', cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'purpose': self.purpose,
            'description': self.description,
            'price': self.price,
            'photo': self.photo,
            'in_stock': self.in_stock,
        }

class CartItem(db.Model):
    __tablename__ = 'cart_items'
    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.Integer, db.ForeignKey('owners.id'), nullable=False)
    medicine_id = db.Column(db.Integer, db.ForeignKey('medicines.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=1)

    def total(self):
        return (self.medicine.price or 0) * self.quantity