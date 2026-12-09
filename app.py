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
def index():
    active_appointments = Appointment.query.filter_by(status='scheduled').order_by(Appointment.scheduled_at).all() 
    return render_template(
        'index.html',
        owners=Owner.query.order_by(Owner.id.desc()).all(),
        pets=Pet.query.order_by(Pet.id.desc()).all(),
        appointments=active_appointments, # <-- Передаем только активные
    )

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

@app.route('/api/owners', methods=['GET', 'POST'])
def owners_api():
    if request.method == 'GET':
        return jsonify([o.to_dict() for o in Owner.query.all()])
    data = request.get_json() or {}
    if not data.get('full_name') or not data.get('phone'):
        return jsonify({'error': 'full_name и phone обязательны'}), 400
    o = Owner(full_name=data['full_name'], phone=data['phone'], email=data.get('email'))
    db.session.add(o)
    db.session.commit()
    return jsonify(o.to_dict()), 201

@app.route('/api/pets', methods=['GET', 'POST'])
def pets_api():
    if request.method == 'GET':
        return jsonify([p.to_dict() for p in Pet.query.all()])
    data = request.get_json() or {}
    for f in ('owner_id', 'name', 'species'):
        if not data.get(f):
            return jsonify({'error': f'{f} обязателен'}), 400
    p = Pet(owner_id=data['owner_id'], name=data['name'], species=data['species'], breed=data.get('breed'), birth_date=data.get('birth_date'))
    db.session.add(p)
    db.session.commit()
    return jsonify(p.to_dict()), 201

@app.route('/api/appointments', methods=['GET', 'POST'])
def appointments_api():
    if request.method == 'GET':
        return jsonify([a.to_dict() for a in Appointment.query.all()])
    data = request.get_json() or {}
    if not data.get('pet_id') or not data.get('scheduled_at'):
        return jsonify({'error': 'pet_id и scheduled_at обязательны'}), 400
    a = Appointment(pet_id=data['pet_id'], scheduled_at=data['scheduled_at'], reason=data.get('reason'), status='scheduled')
    db.session.add(a)
    db.session.commit()
    return jsonify(a.to_dict()), 201

@app.route('/api/appointments/<int:appt_id>/cancel', methods=['PATCH'])
def cancel_appointment(appt_id):
    a = Appointment.query.get_or_404(appt_id)
    a.status = 'cancelled'
    db.session.commit()
    return jsonify(a.to_dict())

@app.route('/api/appointments/<int:appt_id>/complete', methods=['PATCH'])
def complete_appointment(appt_id):
    a = Appointment.query.get_or_404(appt_id)
    a.status = 'done'
    db.session.commit()
    return jsonify(a.to_dict())

@app.route('/api/appointments/<int:appt_id>/reschedule', methods=['PATCH'])
def reschedule_appointment(appt_id):
    a = Appointment.query.get_or_404(appt_id)
    data = request.get_json() or {}
    if not data.get('scheduled_at') or not data.get('reschedule_reason'):
        return jsonify({'error': 'scheduled_at и reschedule_reason обязательны'}), 400
    a.scheduled_at = data['scheduled_at']
    a.reschedule_reason = data['reschedule_reason']
    a.status = 'scheduled'
    db.session.commit()
    return jsonify(a.to_dict())

@app.route('/form/owner', methods=['POST'])
def form_owner():
    db.session.add(Owner(full_name=request.form['full_name'], phone=request.form['phone'], email=request.form.get('email')))
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/form/pet', methods=['POST'])
def form_pet():
    photo_filename = save_photo(request.files.get('photo'))
    db.session.add(Pet(owner_id=int(request.form['owner_id']), name=request.form['name'], species=request.form['species'], breed=request.form.get('breed'), birth_date=request.form.get('birth_date'), photo=photo_filename))
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/form/appointment', methods=['POST'])
def form_appointment():
    db.session.add(Appointment(pet_id=int(request.form['pet_id']), scheduled_at=request.form['scheduled_at'], reason=request.form.get('reason'), status='scheduled'))
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/form/appointment/<int:appt_id>/<action>', methods=['POST'])
def form_appointment_action(appt_id, action):
    a = Appointment.query.get_or_404(appt_id)
    if action == 'cancel':
        a.status = 'cancelled'
    elif action == 'complete':
        a.status = 'done'
    db.session.commit()
    return redirect(url_for('index'))

if __name__ == '__main__':
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    init_db()
    app.run(debug=True, port=5000)