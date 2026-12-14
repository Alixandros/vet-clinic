import sqlite3
import hashlib
import os

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

db_path = os.path.join('instance', 'vet_clinic.db')

if not os.path.exists(db_path):
    print("Ошибка: База данных не найдена. Запустите сервер (py run.py) хотя бы один раз, чтобы она создалась.")
else:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    try:
        cursor.execute(
            "INSERT INTO staff (username, password_hash, full_name, role) VALUES (?, ?, ?, ?)",
            ('dr_ivanow', hash_password('j0uFQ1sq'), 'Иванов И.И. (Врач)', 'vet')
        )
        print("✅ Врач dr_ivanow успешно добавлен.")
    except sqlite3.IntegrityError:
        print("⚠️ Врач dr_ivanow уже существует в базе.")

    # Для других компов возвращений баз данных
    try:
        cursor.execute(
            "INSERT INTO owners (full_name, phone, email, password_hash) VALUES (?, ?, ?, ?)",
            ('Курносенко Александр Сергеевич', '+79854587600', 'alekskurnosenko55@gmail.com', hash_password('12345'))
        )
        print("✅ Клиент +79854587600 успешно добавлен.")
    except sqlite3.IntegrityError:
        print("⚠️ Клиент с таким телефоном уже существует в базе.")
    try:
        cursor.execute(
            "INSERT INTO owners (full_name, phone, email, password_hash) VALUES (?, ?, ?, ?)",
            ('Иванов И.И.', '+7 900 111-22-33', 'ivanov@example.com', hash_password('12345'))
        )
        print("✅ Клиент +7 900 111-22-33 успешно добавлен.")
    except sqlite3.IntegrityError:
        print("⚠️ Клиент с таким телефоном уже существует в базе.")

    conn.commit()
    conn.close()
    print("\nГотово! Теперь вы можете зайти под этими пользователями.")