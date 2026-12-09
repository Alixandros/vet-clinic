import os
import uuid
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, jsonify
from werkzeug.utils import secure_filename
from models import db, Owner, Pet, Appointment

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:1111@localhost:5432/DIPLOMS'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = os.path.join(app.root_path, 'static', 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024
db.init_app(app)

def delete_old_photo(filename):
    if filename:
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        if os.path.exists(filepath):
            os.remove(filepath)

def save_photo(file):
    if file and file.filename:
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4().hex}_{filename}"
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], unique_filename))
        return unique_filename
    return None

def init_db():
    with app.app_context():
        db.create_all()
        if not Owner.query.first():
            o = Owner(full_name='Иванов И.И.', phone='+7 900 111-22-33', email='ivanov@example.com')
            db.session.add(o)
            db.session.flush()
            p = Pet(owner_id=o.id, name='Барсик', species='cat', breed='Британская', birth_date='2021-05-10')
            db.session.add(p)
            db.session.flush()
            db.session.add(Appointment(pet_id=p.id, scheduled_at=datetime.now().strftime('%Y-%m-%dT%H:%M'), status='scheduled', reason='Плановый осмотр'))
            db.session.commit()

@app.route('/')
def home():
    return redirect(url_for('client_login'))

@app.route('/admin')
def admin_index():
    active_appointments = Appointment.query.filter(Appointment.status != 'cancelled').order_by(Appointment.scheduled_at).all()
    return render_template(
        'admin_index.html',
        owners=Owner.query.order_by(Owner.id.desc()).all(),
        pets=Pet.query.order_by(Pet.id.desc()).all(),
        appointments=active_appointments, 
    )

@app.route('/client/login', methods=['GET', 'POST'])
def client_login():
    if request.method == 'POST':
        phone = request.form.get('phone')
        owner = Owner.query.filter(Owner.phone.ilike(f"%{phone.strip()}%")).first()
        if owner:
            return redirect(url_for('client_dashboard', owner_id=owner.id))
        else:
            return render_template('client_login.html', error="Владелец с таким номером не найден.")
    return render_template('client_login.html')

@app.route('/client/<int:owner_id>')
def client_dashboard(owner_id):
    owner = Owner.query.get_or_404(owner_id)
    active_appointments = Appointment.query.join(Pet).filter(
        Pet.owner_id == owner_id, 
        Appointment.status == 'scheduled'
    ).order_by(Appointment.scheduled_at).all()
    history_appointments = Appointment.query.join(Pet).filter(
        Pet.owner_id == owner_id
    ).order_by(Appointment.scheduled_at.desc()).all()
    return render_template('client_dashboard.html', owner=owner, 
                           active_appointments=active_appointments,
                           history_appointments=history_appointments)

@app.route('/client/<int:owner_id>/book', methods=['POST'])
def client_book(owner_id):
    pet_id = int(request.form['pet_id'])
    scheduled_at = request.form['scheduled_at']
    reason = request.form.get('reason') 
    pet = Pet.query.filter_by(id=pet_id, owner_id=owner_id).first()
    if pet:
        db.session.add(Appointment(pet_id=pet_id, scheduled_at=scheduled_at, reason=reason, status='scheduled'))
        db.session.commit()      
    return redirect(url_for('client_dashboard', owner_id=owner_id))

@app.route('/pet/<int:pet_id>')
def pet_card(pet_id):
    pet = Pet.query.get_or_404(pet_id)
    return render_template('pet_card.html', pet=pet)

@app.route('/owner/<int:owner_id>')
def owner_card(owner_id):
    owner = Owner.query.get_or_404(owner_id)
    return render_template('owner_card.html', owner=owner)

@app.route('/pet/<int:pet_id>/history')
def pet_history(pet_id):
    pet = Pet.query.get_or_404(pet_id)
    appointments = Appointment.query.filter_by(pet_id=pet.id).order_by(Appointment.scheduled_at.desc()).all()
    return render_template('pet_history.html', pet=pet, appointments=appointments)

@app.route('/appointment/<int:appt_id>/note', methods=['POST'])
def save_appointment_note(appt_id):
    appt = Appointment.query.get_or_404(appt_id)
    appt.notes = request.form.get('notes')
    db.session.commit()
    return redirect(url_for('pet_history', pet_id=appt.pet_id))

@app.route('/pet/<int:pet_id>/edit', methods=['POST'])
def edit_pet(pet_id):
    pet = Pet.query.get_or_404(pet_id)
    pet.name = request.form['name']
    pet.species = request.form['species']
    pet.breed = request.form.get('breed')
    pet.birth_date = request.form.get('birth_date')
    pet.medical_info = request.form.get('medical_info')
    new_photo = save_photo(request.files.get('photo'))
    if new_photo:
        delete_old_photo(pet.photo)
        pet.photo = new_photo
    db.session.commit()
    return redirect(url_for('pet_card', pet_id=pet.id))

@app.route('/owner/<int:owner_id>/edit', methods=['POST'])
def edit_owner(owner_id):
    owner = Owner.query.get_or_404(owner_id)
    owner.full_name = request.form['full_name']
    owner.phone = request.form['phone']
    owner.email = request.form.get('email')
    new_photo = save_photo(request.files.get('photo'))
    if new_photo:
        delete_old_photo(owner.photo)
        owner.photo = new_photo
    db.session.commit()
    return redirect(url_for('owner_card', owner_id=owner.id))

@app.route('/form/owner', methods=['POST'])
def form_owner():
    db.session.add(Owner(full_name=request.form['full_name'], phone=request.form['phone'], email=request.form.get('email')))
    db.session.commit(); return redirect(url_for('admin_index'))

@app.route('/form/pet', methods=['POST'])
def form_pet():
    photo_filename = save_photo(request.files.get('photo'))
    db.session.add(Pet(owner_id=int(request.form['owner_id']), name=request.form['name'], species=request.form['species'], breed=request.form.get('breed'), birth_date=request.form.get('birth_date'), photo=photo_filename))
    db.session.commit(); return redirect(url_for('admin_index'))

@app.route('/form/appointment', methods=['POST'])
def form_appointment():
    db.session.add(Appointment(pet_id=int(request.form['pet_id']), scheduled_at=request.form['scheduled_at'], reason=request.form.get('reason'), status='scheduled'))
    db.session.commit(); return redirect(url_for('admin_index'))

@app.route('/form/appointment/<int:appt_id>/<action>', methods=['POST'])
def form_appointment_action(appt_id, action):
    a = Appointment.query.get_or_404(appt_id)
    if action == 'cancel':
        a.status = 'cancelled'
    elif action == 'complete':
        a.status = 'done'
    elif action == 'reopen':
        a.status = 'scheduled'
    db.session.commit()
    return redirect(url_for('admin_index'))

if __name__ == '__main__':
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    init_db()
    app.run(debug=True, port=5000)