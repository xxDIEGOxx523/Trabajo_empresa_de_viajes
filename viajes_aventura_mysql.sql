CREATE TABLE IF NOT EXISTS CUSTOMERS (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(150) NOT NULL,
    email VARCHAR(190) NOT NULL UNIQUE,
    phone VARCHAR(30),
    password_hash VARCHAR(255) NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    is_active TINYINT(1) NOT NULL DEFAULT 1,
    role VARCHAR(20) NOT NULL DEFAULT 'customer',
    CHECK (role IN ('admin', 'customer'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS DESTINATIONS (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    country VARCHAR(100) NOT NULL,
    city VARCHAR(100) NOT NULL,
    description TEXT,
    base_cost DECIMAL(12,2) NOT NULL,
    is_active TINYINT(1) NOT NULL DEFAULT 1,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CHECK (base_cost >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS PACKAGES (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    description TEXT,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    total_cost DECIMAL(12,2) NOT NULL,
    max_capacity INT NOT NULL,
    status VARCHAR(30) NOT NULL DEFAULT 'available',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CHECK (end_date >= start_date),
    CHECK (total_cost >= 0),
    CHECK (max_capacity > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS PACKAGE_DESTINATIONS (
    package_id INT NOT NULL,
    destination_id INT NOT NULL,
    display_order INT NOT NULL DEFAULT 1,
    PRIMARY KEY (package_id, destination_id),
    KEY idx_package_destinations_destination (destination_id),
    CONSTRAINT fk_pd_package FOREIGN KEY (package_id) REFERENCES PACKAGES(id) ON DELETE CASCADE,
    CONSTRAINT fk_pd_destination FOREIGN KEY (destination_id) REFERENCES DESTINATIONS(id) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS DEPARTURES (
    id INT AUTO_INCREMENT PRIMARY KEY,
    package_id INT NOT NULL,
    departure_date DATE NOT NULL,
    return_date DATE NOT NULL,
    capacity INT NOT NULL,
    reserved_count INT NOT NULL DEFAULT 0,
    status VARCHAR(20) NOT NULL DEFAULT 'available',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    KEY idx_departures_package (package_id),
    CONSTRAINT fk_departure_package FOREIGN KEY (package_id) REFERENCES PACKAGES(id) ON DELETE RESTRICT,
    CHECK (return_date >= departure_date),
    CHECK (capacity > 0 AND reserved_count >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS RESERVATIONS (
    id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,
    package_id INT NOT NULL,
    reservation_date DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    number_of_people INT NOT NULL,
    total_price DECIMAL(12,2) NOT NULL,
    status VARCHAR(30) NOT NULL DEFAULT 'confirmed',
    departure_id INT,
    KEY idx_reservations_customer (customer_id),
    KEY idx_reservations_package (package_id),
    KEY idx_reservations_departure (departure_id),
    CONSTRAINT fk_res_customer FOREIGN KEY (customer_id) REFERENCES CUSTOMERS(id) ON DELETE RESTRICT,
    CONSTRAINT fk_res_package FOREIGN KEY (package_id) REFERENCES PACKAGES(id) ON DELETE RESTRICT,
    CONSTRAINT fk_res_departure FOREIGN KEY (departure_id) REFERENCES DEPARTURES(id) ON DELETE RESTRICT,
    CHECK (number_of_people > 0 AND total_price >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS RESERVATION_PASSENGERS (
    id INT AUTO_INCREMENT PRIMARY KEY,
    reservation_id INT NOT NULL,
    full_name VARCHAR(150) NOT NULL,
    age INT,
    CONSTRAINT fk_passenger_reservation FOREIGN KEY (reservation_id) REFERENCES RESERVATIONS(id) ON DELETE CASCADE,
    CHECK (age IS NULL OR age BETWEEN 0 AND 120)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS TRIP_STAGES (
    id INT AUTO_INCREMENT PRIMARY KEY,
    departure_id INT NOT NULL,
    stage_name VARCHAR(150) NOT NULL,
    description TEXT,
    status VARCHAR(20) NOT NULL DEFAULT 'pending',
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_by INT NOT NULL,
    KEY idx_trip_stages_departure (departure_id),
    CONSTRAINT fk_stage_departure FOREIGN KEY (departure_id) REFERENCES DEPARTURES(id) ON DELETE CASCADE,
    CONSTRAINT fk_stage_user FOREIGN KEY (updated_by) REFERENCES CUSTOMERS(id) ON DELETE RESTRICT,
    CHECK (status IN ('pending', 'in_progress', 'completed'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


CREATE TABLE IF NOT EXISTS TRIP_STAGE_HISTORY (
    id INT AUTO_INCREMENT PRIMARY KEY,
    trip_stage_id INT NOT NULL,
    status VARCHAR(20) NOT NULL,
    description TEXT,
    changed_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    changed_by INT NOT NULL,
    KEY idx_stage_history_stage (trip_stage_id),
    CONSTRAINT fk_stage_history_stage FOREIGN KEY (trip_stage_id) REFERENCES TRIP_STAGES(id) ON DELETE CASCADE,
    CONSTRAINT fk_stage_history_user FOREIGN KEY (changed_by) REFERENCES CUSTOMERS(id) ON DELETE RESTRICT,
    CHECK (status IN ('pending', 'in_progress', 'completed'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
