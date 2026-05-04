-- ============================
-- TABLES DE BASE
-- ============================

CREATE TABLE city (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    region TEXT NOT NULL
);

CREATE TABLE sector (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    city_id INTEGER NOT NULL,
    FOREIGN KEY (city_id) REFERENCES city(id)
);

CREATE TABLE job_offer (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    source TEXT NOT NULL,  -- ex: Indeed, Job Leads, MeteoJob
    city_id INTEGER NOT NULL,
    sector_id INTEGER NOT NULL,
    FOREIGN KEY (city_id) REFERENCES city(id),
    FOREIGN KEY (sector_id) REFERENCES sector(id)
);

CREATE TABLE skill (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL
);

CREATE TABLE user (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    city_id INTEGER,
    FOREIGN KEY (city_id) REFERENCES city(id)
);

-- ============================
-- TABLES D’ASSOCIATION
-- ============================

CREATE TABLE user_skill (
    user_id INTEGER NOT NULL,
    skill_id INTEGER NOT NULL,
    PRIMARY KEY (user_id, skill_id),
    FOREIGN KEY (user_id) REFERENCES user(id),
    FOREIGN KEY (skill_id) REFERENCES skill(id)
);

CREATE TABLE joboffer_skill (
    joboffer_id INTEGER NOT NULL,
    skill_id INTEGER NOT NULL,
    PRIMARY KEY (joboffer_id, skill_id),
    FOREIGN KEY (joboffer_id) REFERENCES job_offer(id),
    FOREIGN KEY (skill_id) REFERENCES skill(id)
);

CREATE TABLE sector_skill (
    sector_id INTEGER NOT NULL,
    skill_id INTEGER NOT NULL,
    PRIMARY KEY (sector_id, skill_id),
    FOREIGN KEY (sector_id) REFERENCES sector(id),
    FOREIGN KEY (skill_id) REFERENCES skill(id)
);

-- ============================
-- QUALITÉS OPPOSÉES (MINDSET)
-- ============================

CREATE TABLE quality_pair (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    label TEXT NOT NULL,       -- ex: "Confiance en soi / Surconfiance"
    option_a TEXT NOT NULL,    -- ex: "Confiance en soi"
    option_b TEXT NOT NULL     -- ex: "Surconfiance"
);

CREATE TABLE user_quality_choice (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    qualitypair_id INTEGER NOT NULL,
    chosen_option TEXT NOT NULL CHECK (chosen_option IN ('A','B')),
    FOREIGN KEY (user_id) REFERENCES user(id),
    FOREIGN KEY (qualitypair_id) REFERENCES quality_pair(id)
);

