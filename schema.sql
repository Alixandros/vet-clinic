CREATE TABLE IF NOT EXISTS owners (
    id INTEGER PRIMARY KEY,
    full_name TEXT NOT NULL,
    phone TEXT NOT NULL,
    email TEXT
);

CREATE TABLE IF NOT EXISTS pets (
    id INTEGER PRIMARY KEY,
    owner_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    species TEXT NOT NULL,
    breed TEXT,
    birth_date TEXT,
    FOREIGN KEY (owner_id) REFERENCES owners(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS appointments (
    id INTEGER PRIMARY KEY,
    pet_id INTEGER NOT NULL,
    scheduled_at TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'scheduled',
    reason TEXT,
    reschedule_reason TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (pet_id) REFERENCES pets(id) ON DELETE CASCADE
);

CREATE SEQUENCE IF NOT EXISTS owners_id_seq;
CREATE SEQUENCE IF NOT EXISTS pets_id_seq;
CREATE SEQUENCE IF NOT EXISTS appointments_id_seq;

ALTER TABLE owners ALTER COLUMN id SET DEFAULT nextval('owners_id_seq');
ALTER TABLE pets ALTER COLUMN id SET DEFAULT nextval('pets_id_seq');
ALTER TABLE appointments ALTER COLUMN id SET DEFAULT nextval('appointments_id_seq');

SELECT * FROM owners
SELECT * FROM pets
SELECT * FROM appointments

ALTER TABLE pets ADD COLUMN photo TEXT;
ALTER TABLE owners ADD COLUMN photo TEXT;
ALTER TABLE appointments ADD COLUMN notes TEXT;
ALTER TABLE pets ADD COLUMN medical_info TEXT;
ALTER TABLE owners ADD COLUMN password_hash TEXT;

CREATE TABLE IF NOT EXISTS staff (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    full_name VARCHAR(200) NOT NULL
);