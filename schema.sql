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
SELECT * FROM staff

ALTER TABLE pets ADD COLUMN photo TEXT;
ALTER TABLE owners ADD COLUMN photo TEXT;
ALTER TABLE appointments ADD COLUMN notes TEXT;
ALTER TABLE pets ADD COLUMN medical_info TEXT;
ALTER TABLE owners ADD COLUMN password_hash TEXT;

INSERT INTO staff (username, password_hash, full_name) 
VALUES ('admin', '240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9', 'Главный врач')
ON CONFLICT (username) DO NOTHING;

UPDATE owners 
SET password_hash = '5994471abb01112afcc18159f6cc74b4f511b99806da59b3caf5a9c173cacfc5' 
WHERE password_hash IS NULL;

ALTER TABLE staff ADD COLUMN role VARCHAR(20) DEFAULT 'vet';
UPDATE staff SET role = 'admin' WHERE username = 'admin';

CREATE TABLE IF NOT EXISTS vaccinations (
    id INTEGER PRIMARY KEY,
    pet_id INTEGER NOT NULL,
    vaccine_name TEXT NOT NULL,
    vaccinated_at TEXT NOT NULL,
    doctor TEXT,
    notes TEXT,
    created_at TEXT,
    FOREIGN KEY (pet_id) REFERENCES pets(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS medicines (
    id INTEGER PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    purpose VARCHAR(200),
    description TEXT,
    price DOUBLE PRECISION NOT NULL DEFAULT 0,
    photo VARCHAR(255),
    in_stock BOOLEAN DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS cart_items (
    id INTEGER PRIMARY KEY,
    owner_id INTEGER NOT NULL,
    medicine_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL DEFAULT 1,
    FOREIGN KEY (owner_id) REFERENCES owners(id) ON DELETE CASCADE,
    FOREIGN KEY (medicine_id) REFERENCES medicines(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS orders (
    id SERIAL PRIMARY KEY,
    owner_id INTEGER NOT NULL,
    created_at VARCHAR(30) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'new',
    total DOUBLE PRECISION NOT NULL DEFAULT 0,
    FOREIGN KEY (owner_id) REFERENCES owners(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS order_items (
    id SERIAL PRIMARY KEY,
    order_id INTEGER NOT NULL,
    medicine_id INTEGER NOT NULL,
    medicine_name VARCHAR(200) NOT NULL,
    price DOUBLE PRECISION NOT NULL DEFAULT 0,
    quantity INTEGER NOT NULL DEFAULT 1,
    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
    FOREIGN KEY (medicine_id) REFERENCES medicines(id)
);

CREATE TABLE IF NOT EXISTS animal_facts (
    id SERIAL PRIMARY KEY,
    animal VARCHAR(100) NOT NULL,
    fact TEXT NOT NULL,
    photo VARCHAR(255)
);

CREATE TABLE IF NOT EXISTS vet_references (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    animal VARCHAR(200),
    symptoms TEXT,
    action TEXT,
    photo VARCHAR(255)
);