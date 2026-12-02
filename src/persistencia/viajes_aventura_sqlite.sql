PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS CUSTOMERS (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    phone TEXT,
    password_hash TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
    role TEXT NOT NULL DEFAULT 'customer' CHECK (role IN ('admin', 'customer'))
);

CREATE TABLE IF NOT EXISTS DESTINATIONS (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    country TEXT NOT NULL,
    city TEXT NOT NULL,
    description TEXT,
    base_cost NUMERIC NOT NULL CHECK (base_cost >= 0),
    is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS PACKAGES (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT,
    start_date TEXT NOT NULL,
    end_date TEXT NOT NULL,
    total_cost NUMERIC NOT NULL CHECK (total_cost >= 0),
    max_capacity INTEGER NOT NULL CHECK (max_capacity > 0),
    status TEXT NOT NULL DEFAULT 'available',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CHECK (end_date >= start_date)
);

CREATE TABLE IF NOT EXISTS PACKAGE_DESTINATIONS (
    package_id INTEGER NOT NULL,
    destination_id INTEGER NOT NULL,
    display_order INTEGER NOT NULL DEFAULT 1,
    PRIMARY KEY (package_id, destination_id),
    FOREIGN KEY (package_id) REFERENCES PACKAGES(id) ON DELETE CASCADE,
    FOREIGN KEY (destination_id) REFERENCES DESTINATIONS(id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS DEPARTURES (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    package_id INTEGER NOT NULL,
    departure_date TEXT NOT NULL,
    return_date TEXT NOT NULL,
    capacity INTEGER NOT NULL CHECK (capacity > 0),
    reserved_count INTEGER NOT NULL DEFAULT 0 CHECK (reserved_count >= 0),
    status TEXT NOT NULL DEFAULT 'available' CHECK (status IN ('available', 'closed', 'cancelled')),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (package_id) REFERENCES PACKAGES(id) ON DELETE RESTRICT,
    CHECK (return_date >= departure_date)
);

CREATE TABLE IF NOT EXISTS RESERVATIONS (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    package_id INTEGER NOT NULL,
    reservation_date TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    number_of_people INTEGER NOT NULL CHECK (number_of_people > 0),
    total_price NUMERIC NOT NULL CHECK (total_price >= 0),
    status TEXT NOT NULL DEFAULT 'confirmed' CHECK (status IN ('confirmed', 'cancelled', 'completed')),
    departure_id INTEGER,
    FOREIGN KEY (customer_id) REFERENCES CUSTOMERS(id) ON DELETE RESTRICT,
    FOREIGN KEY (package_id) REFERENCES PACKAGES(id) ON DELETE RESTRICT,
    FOREIGN KEY (departure_id) REFERENCES DEPARTURES(id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS RESERVATION_PASSENGERS (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    reservation_id INTEGER NOT NULL,
    full_name TEXT NOT NULL,
    age INTEGER,
    FOREIGN KEY (reservation_id) REFERENCES RESERVATIONS(id) ON DELETE CASCADE,
    CHECK (age IS NULL OR age BETWEEN 0 AND 120)
);

CREATE TABLE IF NOT EXISTS TRIP_STAGES (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    departure_id INTEGER NOT NULL,
    stage_name TEXT NOT NULL,
    description TEXT,
    status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'in_progress', 'completed')),
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_by INTEGER NOT NULL,
    FOREIGN KEY (departure_id) REFERENCES DEPARTURES(id) ON DELETE CASCADE,
    FOREIGN KEY (updated_by) REFERENCES CUSTOMERS(id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS TRIP_STAGE_HISTORY (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    trip_stage_id INTEGER NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('pending', 'in_progress', 'completed')),
    description TEXT,
    changed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    changed_by INTEGER NOT NULL,
    FOREIGN KEY (trip_stage_id) REFERENCES TRIP_STAGES(id) ON DELETE CASCADE,
    FOREIGN KEY (changed_by) REFERENCES CUSTOMERS(id) ON DELETE RESTRICT
);

CREATE INDEX IF NOT EXISTS idx_reservations_customer ON RESERVATIONS(customer_id);
CREATE INDEX IF NOT EXISTS idx_reservations_package ON RESERVATIONS(package_id);
CREATE INDEX IF NOT EXISTS idx_departures_package ON DEPARTURES(package_id);
CREATE INDEX IF NOT EXISTS idx_trip_stages_departure ON TRIP_STAGES(departure_id);
CREATE INDEX IF NOT EXISTS idx_package_destinations_destination ON PACKAGE_DESTINATIONS(destination_id);
