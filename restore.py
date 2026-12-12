import sqlite3
import hashlib
import os

def hash_pass(p):
    return hashlib.sha256(p.encode()).hexdigest()
db_path = os.path.join('instance', 'vet_clinic.db')
if not os.path.exists(db_path):
    db_path = 'vet_clinic.db'
conn = sqlite3.connect(db_path)
c = conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS owners (
    id INTEGER PRIMARY KEY, full_name TEXT, phone TEXT, email TEXT, photo TEXT, password_hash TEXT)''')
c.execute('''CREATE TABLE IF NOT EXISTS pets (
    id INTEGER PRIMARY KEY, owner_id INTEGER, name TEXT, species TEXT, breed TEXT, 
    birth_date TEXT, photo TEXT, medical_info TEXT)''')
c.execute('''CREATE TABLE IF NOT EXISTS appointments (
    id INTEGER PRIMARY KEY, pet_id INTEGER, scheduled_at TEXT, status TEXT, 
    reason TEXT, reschedule_reason TEXT, created_at TEXT, notes TEXT)''')
c.execute('''CREATE TABLE IF NOT EXISTS staff (
    id INTEGER PRIMARY KEY, username TEXT, password_hash TEXT, full_name TEXT, role TEXT)''')
c.execute("DELETE FROM owners")
c.execute("DELETE FROM pets")
c.execute("DELETE FROM appointments")
c.execute("DELETE FROM staff")
c.execute("INSERT INTO staff (username, password_hash, full_name, role) VALUES (?, ?, ?, ?)",
          ('admin', hash_pass('admin123'), 'Главный врач', 'admin'))
c.execute("INSERT INTO staff (username, password_hash, full_name, role) VALUES (?, ?, ?, ?)",
          ('dr_ivanow', hash_pass('j0uFQ1sq'), 'Иванов И.И. (Врач)', 'vet'))
c.execute("INSERT INTO owners (full_name, phone, email, password_hash) VALUES (?, ?, ?, ?)",
          ('Курносенко Александр Сергеевич', '+79854587600', 'alekskurnosenko55@gmail.com', hash_pass('12345')))
c.execute("INSERT INTO owners (full_name, phone, email, password_hash) VALUES (?, ?, ?, ?)",
          ('Иванов И.И.', '+7 900 111-22-33', 'ivanov@example.com', hash_pass('12345')))
c.execute("SELECT id FROM owners ORDER BY id")
owners = c.fetchall()
c.execute("INSERT INTO pets (owner_id, name, species, breed, birth_date) VALUES (?, ?, ?, ?, ?)",
          (owners[0][0], 'Ася', 'cat', 'Шотландская', '2013-07-02'))
c.execute("INSERT INTO pets (owner_id, name, species, breed, birth_date) VALUES (?, ?, ?, ?, ?)",
          (owners[1][0], 'Барсик', 'cat', 'Британская', '2021-05-10'))
c.execute("SELECT id FROM pets ORDER BY id")
pets = c.fetchall()
c.execute("INSERT INTO appointments (pet_id, scheduled_at, status, reason, notes) VALUES (?, ?, ?, ?, ?)",
          (pets[1][0], '2026-12-08 20:27', 'done', 'Плановый осмотр', 'Всё в порядке'))
c.execute("INSERT INTO appointments (pet_id, scheduled_at, status, reason) VALUES (?, ?, ?, ?)",
          (pets[0][0], '2026-12-17 22:35', 'scheduled', 'Заболела'))

conn.commit()
conn.close()
print("✅ База данных идеально очищена и восстановлена!")