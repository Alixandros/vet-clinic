import os
from app import app, db, init_db

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

with app.app_context():
    init_db()

if __name__ == '__main__':
    print("Сервер Ветеринарной клиники запускается...")
    print("Адрес: http://127.0.0.1:5000")
    print("Для остановки нажмите Ctrl+C")

    app.run(debug=True, host='127.0.0.1', port=5000)