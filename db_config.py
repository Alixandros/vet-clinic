import os

SQLALCHEMY_DATABASE_URI = 'sqlite:///vet_clinic.db'
SQLALCHEMY_TRACK_MODIFICATIONS = False

SQLALCHEMY_ENGINE_OPTIONS = {
    'pool_pre_ping': True,
    'pool_recycle': 280,
}

def init_db_config(app, db):
    app.config['SQLALCHEMY_DATABASE_URI'] = SQLALCHEMY_DATABASE_URI
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = SQLALCHEMY_TRACK_MODIFICATIONS
    app.config['SQLALCHEMY_ENGINE_OPTIONS'] = SQLALCHEMY_ENGINE_OPTIONS
    db.init_app(app)

def test_connection(app, db):
    from sqlalchemy import text
    try:
        with app.app_context():
            db.session.execute(text('SELECT 1'))
        return True
    except Exception as e:
        print(f"[DB] Ошибка подключения к базе данных: {e}")
        return False