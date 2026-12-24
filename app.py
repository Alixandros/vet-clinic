import os
import uuid
import hashlib
import secrets
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.utils import secure_filename
from models import (db, Owner, Pet, Appointment, Staff, Vaccination, Medicine, CartItem, Order, OrderItem, AnimalFact, VetReference)
from db_config import init_db_config

app = Flask(__name__)
app.secret_key = 'super_secret_vet_key_12345'
init_db_config(app, db)
app.config['UPLOAD_FOLDER'] = os.path.join(app.root_path, 'static', 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def generate_password():
    return secrets.token_urlsafe(6)

def save_photo(file):
    if file and file.filename:
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4().hex}_{filename}"
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], unique_filename))
        return unique_filename
    return None

def delete_old_photo(filename):
    if filename:
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        if os.path.exists(filepath):
            os.remove(filepath)

def init_db():
    with app.app_context():
        db.create_all()
        if not Staff.query.first():
            db.session.add(Staff(
                username='admin',
                password_hash=hash_password('admin123'),
                full_name='Главный врач',
                role='admin'
            ))
            db.session.commit()

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        login_input = request.form.get('login').strip()
        password_input = request.form.get('password')
        hashed_input = hash_password(password_input)
        staff = Staff.query.filter_by(username=login_input).first()
        if staff and staff.password_hash == hashed_input:
            session['user_type'] = 'staff'
            session['role'] = staff.role
            session['user_name'] = staff.full_name
            session['staff_id'] = staff.id
            return redirect(url_for('admin_index'))

        owner = Owner.query.filter(Owner.phone.ilike(f"%{login_input}%")).first()
        if owner and owner.password_hash == hashed_input:
            session['user_type'] = 'client'
            session['owner_id'] = owner.id
            session['user_name'] = owner.full_name
            return redirect(url_for('client_dashboard', owner_id=owner.id))

        return render_template('login.html', error="Неверный логин/телефон или пароль")

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/vet-references')
def vet_references():
    references = VetReference.query.order_by(VetReference.id).all()
    return render_template('vet_references.html', references=references)

@app.route('/animal-facts')
def animal_facts():
    facts = AnimalFact.query.order_by(AnimalFact.id).all()
    return render_template('animal_facts.html', facts=facts)

@app.route('/admin')
def admin_index():
    if session.get('user_type') != 'staff':
        return redirect(url_for('login'))

    staff_list = Staff.query.all() if session.get('role') == 'admin' else []
    active_appointments = Appointment.query.filter(
        Appointment.status != 'cancelled'
    ).order_by(Appointment.scheduled_at).all()
    new_owner_pass = session.pop('new_owner_pass', None)
    new_staff_pass = session.pop('new_staff_pass', None)
    orders_count = Order.query.count()
    return render_template(
        'admin_index.html',
        owners=Owner.query.order_by(Owner.id.desc()).all(),
        pets=Pet.query.order_by(Pet.id.desc()).all(),
        appointments=active_appointments,
        staff_list=staff_list,
        new_owner_pass=new_owner_pass,
        new_staff_pass=new_staff_pass,
        medicines=Medicine.query.order_by(Medicine.id.desc()).all(),
        orders=Order.query.order_by(Order.id.desc()).all(),
        orders_count=orders_count,
        facts=AnimalFact.query.order_by(AnimalFact.id.desc()).all(),
        references=VetReference.query.order_by(VetReference.id.desc()).all()
    )

@app.route('/admin/orders')
def admin_orders():
    if session.get('user_type') != 'staff':
        return redirect(url_for('login'))
    orders = Order.query.order_by(Order.id.desc()).all()
    return render_template('admin_orders.html', orders=orders)

@app.route('/form/staff', methods=['POST'])
def form_staff():
    if session.get('role') != 'admin':
        return redirect(url_for('admin_index'))

    username = request.form['username']
    full_name = request.form['full_name']
    role = request.form['role']
    password = generate_password()
    if Staff.query.filter_by(username=username).first():
        session['new_staff_pass'] = f"Ошибка: Логин '{username}' уже занят!"
    else:
        db.session.add(Staff(
            username=username,
            password_hash=hash_password(password),
            full_name=full_name,
            role=role
        ))
        db.session.commit()
        session['new_staff_pass'] = (
            f"Сотрудник {full_name} добавлен! "
            f"Логин: {username}, Пароль: {password}"
        )

    return redirect(url_for('admin_index'))

@app.route('/staff/<int:staff_id>/delete', methods=['POST'])
def delete_staff(staff_id):
    if session.get('role') != 'admin':
        return redirect(url_for('admin_index'))

    staff = Staff.query.get_or_404(staff_id)
    if staff.username != 'admin':
        db.session.delete(staff)
        db.session.commit()

    return redirect(url_for('admin_index'))

@app.route('/client/<int:owner_id>')
def client_dashboard(owner_id):
    if session.get('user_type') != 'client' or session.get('owner_id') != owner_id:
        return redirect(url_for('login'))

    owner = Owner.query.get_or_404(owner_id)
    active_appointments = Appointment.query.join(Pet).filter(
        Pet.owner_id == owner_id,
        Appointment.status == 'scheduled'
    ).order_by(Appointment.scheduled_at).all()
    history_appointments = Appointment.query.join(Pet).filter(
        Pet.owner_id == owner_id
    ).order_by(Appointment.scheduled_at.desc()).all()
    medicines = Medicine.query.filter_by(in_stock=True).order_by(Medicine.name).all()
    cart = CartItem.query.filter_by(owner_id=owner_id).all()
    cart_total = sum(item.total() for item in cart)
    orders_count = Order.query.filter_by(owner_id=owner_id).count()
    return render_template(
        'client_dashboard.html',
        owner=owner,
        active_appointments=active_appointments,
        history_appointments=history_appointments,
        medicines=medicines,
        cart=cart,
        cart_total=cart_total,
        orders_count=orders_count
    )

@app.route('/client/<int:owner_id>/book', methods=['POST'])
def client_book(owner_id):
    if session.get('user_type') != 'client' or session.get('owner_id') != owner_id:
        return redirect(url_for('login'))

    pet_id = int(request.form['pet_id'])
    scheduled_at = request.form['scheduled_at']
    reason = request.form.get('reason')
    pet = Pet.query.filter_by(id=pet_id, owner_id=owner_id).first()
    if pet:
        db.session.add(Appointment(
            pet_id=pet_id,
            scheduled_at=scheduled_at,
            reason=reason,
            status='scheduled'
        ))
        db.session.commit()

    return redirect(url_for('client_dashboard', owner_id=owner_id))

@app.route('/client/<int:owner_id>/cart/add/<int:medicine_id>', methods=['POST'])
def add_to_cart(owner_id, medicine_id):
    if session.get('user_type') != 'client' or session.get('owner_id') != owner_id:
        return redirect(url_for('login'))

    Medicine.query.get_or_404(medicine_id)

    item = CartItem.query.filter_by(
        owner_id=owner_id,
        medicine_id=medicine_id
    ).first()

    if item:
        item.quantity += 1
    else:
        db.session.add(CartItem(
            owner_id=owner_id,
            medicine_id=medicine_id,
            quantity=1
        ))

    db.session.commit()
    return redirect(url_for('client_dashboard', owner_id=owner_id) + '#cart')

@app.route('/client/<int:owner_id>/cart/item/<int:item_id>/update', methods=['POST'])
def update_cart_item(owner_id, item_id):
    if session.get('user_type') != 'client' or session.get('owner_id') != owner_id:
        return redirect(url_for('login'))

    item = CartItem.query.get_or_404(item_id)
    if item.owner_id != owner_id:
        return redirect(url_for('client_dashboard', owner_id=owner_id))

    qty = int(request.form.get('quantity', 1))
    if qty <= 0:
        db.session.delete(item)
    else:
        item.quantity = qty

    db.session.commit()
    return redirect(url_for('client_dashboard', owner_id=owner_id) + '#cart')

@app.route('/client/<int:owner_id>/cart/item/<int:item_id>/delete', methods=['POST'])
def delete_cart_item(owner_id, item_id):
    if session.get('user_type') != 'client' or session.get('owner_id') != owner_id:
        return redirect(url_for('login'))

    item = CartItem.query.get_or_404(item_id)
    if item.owner_id == owner_id:
        db.session.delete(item)
        db.session.commit()

    return redirect(url_for('client_dashboard', owner_id=owner_id) + '#cart')

@app.route('/client/<int:owner_id>/cart/clear', methods=['POST'])
def clear_cart(owner_id):
    if session.get('user_type') != 'client' or session.get('owner_id') != owner_id:
        return redirect(url_for('login'))

    CartItem.query.filter_by(owner_id=owner_id).delete()
    db.session.commit()
    return redirect(url_for('client_dashboard', owner_id=owner_id) + '#cart')

@app.route('/client/<int:owner_id>/order', methods=['POST'])
def place_order(owner_id):
    if session.get('user_type') != 'client' or session.get('owner_id') != owner_id:
        return redirect(url_for('login'))

    cart = CartItem.query.filter_by(owner_id=owner_id).all()
    if not cart:
        return redirect(url_for('client_dashboard', owner_id=owner_id) + '#cart')

    order = Order(
        owner_id=owner_id,
        created_at=datetime.now().strftime('%Y-%m-%d %H:%M'),
        status='new',
        total=0
    )
    db.session.add(order)
    db.session.flush()
    total_sum = 0
    for item in cart:
        med = item.medicine
        oi = OrderItem(
            order_id=order.id,
            medicine_id=med.id,
            medicine_name=med.name,
            price=med.price or 0,
            quantity=item.quantity
        )
        db.session.add(oi)
        total_sum += (med.price or 0) * item.quantity

    order.total = total_sum
    CartItem.query.filter_by(owner_id=owner_id).delete()
    db.session.commit()

    return redirect(url_for('client_orders', owner_id=owner_id))

@app.route('/client/<int:owner_id>/orders')
def client_orders(owner_id):
    if session.get('user_type') != 'client' or session.get('owner_id') != owner_id:
        return redirect(url_for('login'))

    owner = Owner.query.get_or_404(owner_id)
    orders = Order.query.filter_by(owner_id=owner_id).order_by(Order.id.desc()).all()
    return render_template('client_orders.html', owner=owner, orders=orders)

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
    appointments = Appointment.query.filter_by(
        pet_id=pet.id
    ).order_by(Appointment.scheduled_at.desc()).all()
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
    password = generate_password()
    db.session.add(Owner(
        full_name=request.form['full_name'],
        phone=request.form['phone'],
        email=request.form.get('email'),
        password_hash=hash_password(password)
    ))
    db.session.commit()
    session['new_owner_pass'] = (
        f"Клиент добавлен! Телефон: {request.form['phone']}, Пароль: {password}"
    )
    return redirect(url_for('admin_index'))

@app.route('/form/pet', methods=['POST'])
def form_pet():
    photo_filename = save_photo(request.files.get('photo'))
    db.session.add(Pet(
        owner_id=int(request.form['owner_id']),
        name=request.form['name'],
        species=request.form['species'],
        breed=request.form.get('breed'),
        birth_date=request.form.get('birth_date'),
        photo=photo_filename
    ))
    db.session.commit()
    return redirect(url_for('admin_index'))

@app.route('/form/appointment', methods=['POST'])
def form_appointment():
    db.session.add(Appointment(
        pet_id=int(request.form['pet_id']),
        scheduled_at=request.form['scheduled_at'],
        reason=request.form.get('reason'),
        status='scheduled'
    ))
    db.session.commit()
    return redirect(url_for('admin_index'))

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

@app.route('/pet/<int:pet_id>/vaccination', methods=['POST'])
def add_vaccination(pet_id):
    if session.get('user_type') != 'staff':
        return redirect(url_for('login'))

    pet = Pet.query.get_or_404(pet_id)
    vaccine_name = request.form.get('vaccine_name', '').strip()
    vaccinated_at = request.form.get('vaccinated_at', '').strip()
    doctor = request.form.get('doctor', '').strip()
    notes = request.form.get('notes', '').strip()
    if vaccine_name and vaccinated_at:
        db.session.add(Vaccination(
            pet_id=pet.id,
            vaccine_name=vaccine_name,
            vaccinated_at=vaccinated_at,
            doctor=doctor or session.get('user_name'),
            notes=notes,
            created_at=datetime.now().strftime('%Y-%m-%d %H:%M')
        ))
        db.session.commit()

    return redirect(url_for('pet_card', pet_id=pet.id))

@app.route('/vaccination/<int:vacc_id>/delete', methods=['POST'])
def delete_vaccination(vacc_id):
    if session.get('user_type') != 'staff':
        return redirect(url_for('login'))

    vacc = Vaccination.query.get_or_404(vacc_id)
    pet_id = vacc.pet_id
    db.session.delete(vacc)
    db.session.commit()
    return redirect(url_for('pet_card', pet_id=pet_id))

@app.route('/form/medicine', methods=['POST'])
def form_medicine():
    if session.get('user_type') != 'staff':
        return redirect(url_for('login'))

    photo_filename = save_photo(request.files.get('photo'))
    db.session.add(Medicine(
        name=request.form['name'],
        purpose=request.form.get('purpose'),
        description=request.form.get('description'),
        price=float(request.form.get('price') or 0),
        photo=photo_filename,
        in_stock=bool(request.form.get('in_stock'))
    ))
    db.session.commit()
    return redirect(url_for('admin_index'))

@app.route('/medicine/<int:medicine_id>/delete', methods=['POST'])
def delete_medicine(medicine_id):
    if session.get('user_type') != 'staff':
        return redirect(url_for('login'))

    medicine = Medicine.query.get_or_404(medicine_id)
    delete_old_photo(medicine.photo)
    db.session.delete(medicine)
    db.session.commit()
    return redirect(url_for('admin_index'))

@app.route('/order/<int:order_id>/delete', methods=['POST'])
def delete_order(order_id):
    if session.get('user_type') != 'staff':
        return redirect(url_for('login'))

    order = Order.query.get_or_404(order_id)
    db.session.delete(order)
    db.session.commit()

    return redirect(request.referrer or url_for('admin_orders'))

@app.route('/form/fact', methods=['POST'])
def form_fact():
    if session.get('role') != 'admin':
        return redirect(url_for('admin_index'))

    photo_filename = save_photo(request.files.get('photo'))
    db.session.add(AnimalFact(
        animal=request.form['animal'],
        fact=request.form['fact'],
        photo=photo_filename
    ))
    db.session.commit()
    return redirect(url_for('admin_index') + '#facts')

@app.route('/fact/<int:fact_id>/edit', methods=['POST'])
def edit_fact(fact_id):
    if session.get('role') != 'admin':
        return redirect(url_for('admin_index'))

    fact = AnimalFact.query.get_or_404(fact_id)
    fact.animal = request.form['animal']
    fact.fact = request.form['fact']
    new_photo = save_photo(request.files.get('photo'))
    if new_photo:
        delete_old_photo(fact.photo)
        fact.photo = new_photo

    db.session.commit()
    return redirect(url_for('admin_index') + '#facts')

@app.route('/fact/<int:fact_id>/delete', methods=['POST'])
def delete_fact(fact_id):
    if session.get('role') != 'admin':
        return redirect(url_for('admin_index'))

    fact = AnimalFact.query.get_or_404(fact_id)
    delete_old_photo(fact.photo)
    db.session.delete(fact)
    db.session.commit()
    return redirect(url_for('admin_index') + '#facts')

@app.route('/form/reference', methods=['POST'])
def form_reference():
    if session.get('role') != 'admin':
        return redirect(url_for('admin_index'))

    photo_filename = save_photo(request.files.get('photo'))
    db.session.add(VetReference(
        title=request.form['title'],
        animal=request.form.get('animal'),
        symptoms=request.form.get('symptoms'),
        action=request.form.get('action'),
        photo=photo_filename
    ))
    db.session.commit()
    return redirect(url_for('admin_index') + '#references')

@app.route('/reference/<int:ref_id>/edit', methods=['POST'])
def edit_reference(ref_id):
    if session.get('role') != 'admin':
        return redirect(url_for('admin_index'))

    ref = VetReference.query.get_or_404(ref_id)
    ref.title = request.form['title']
    ref.animal = request.form.get('animal')
    ref.symptoms = request.form.get('symptoms')
    ref.action = request.form.get('action')
    new_photo = save_photo(request.files.get('photo'))
    if new_photo:
        delete_old_photo(ref.photo)
        ref.photo = new_photo

    db.session.commit()
    return redirect(url_for('admin_index') + '#references')

@app.route('/reference/<int:ref_id>/delete', methods=['POST'])
def delete_reference(ref_id):
    if session.get('role') != 'admin':
        return redirect(url_for('admin_index'))

    ref = VetReference.query.get_or_404(ref_id)
    delete_old_photo(ref.photo)
    db.session.delete(ref)
    db.session.commit()
    return redirect(url_for('admin_index') + '#references')

if __name__ == '__main__':
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    init_db()
    app.run(debug=True, port=5000)