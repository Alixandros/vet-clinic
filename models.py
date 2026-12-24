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
    orders = db.relationship('Order', backref='owner', cascade='all, delete-orphan')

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

    pet = db.relationship(
        'Pet',
        backref=db.backref('vaccinations', cascade='all, delete-orphan')
    )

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
    order_items = db.relationship('OrderItem', backref='medicine')

class CartItem(db.Model):
    __tablename__ = 'cart_items'
    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.Integer, db.ForeignKey('owners.id'), nullable=False)
    medicine_id = db.Column(db.Integer, db.ForeignKey('medicines.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=1)

    def total(self):
        return (self.medicine.price or 0) * self.quantity

class Order(db.Model):
    __tablename__ = 'orders'
    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.Integer, db.ForeignKey('owners.id'), nullable=False)
    created_at = db.Column(db.String(30), nullable=False)
    status = db.Column(db.String(20), nullable=False, default='new')
    total = db.Column(db.Float, nullable=False, default=0)
    items = db.relationship('OrderItem', backref='order', cascade='all, delete-orphan')

class OrderItem(db.Model):
    __tablename__ = 'order_items'
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False)
    medicine_id = db.Column(db.Integer, db.ForeignKey('medicines.id'), nullable=False)
    medicine_name = db.Column(db.String(200), nullable=False)
    price = db.Column(db.Float, nullable=False, default=0)
    quantity = db.Column(db.Integer, nullable=False, default=1)

    def total(self):
        return (self.price or 0) * self.quantity

class AnimalFact(db.Model):
    __tablename__ = 'animal_facts'
    id = db.Column(db.Integer, primary_key=True)
    animal = db.Column(db.String(100), nullable=False)
    fact = db.Column(db.Text, nullable=False)
    photo = db.Column(db.String(255))

class VetReference(db.Model):
    __tablename__ = 'vet_references'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    animal = db.Column(db.String(200))
    symptoms = db.Column(db.Text)
    action = db.Column(db.Text)
    photo = db.Column(db.String(255))