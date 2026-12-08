CREATE TABLE specialties (
    id   INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS "groups" (
    id           INTEGER PRIMARY KEY,
    name         TEXT NOT NULL UNIQUE,
    specialty_id INTEGER NOT NULL REFERENCES specialties(id)
);
CREATE TABLE students (
    id             INTEGER PRIMARY KEY,
    last_name      TEXT NOT NULL CHECK (length(trim(last_name)) > 0),
    first_name     TEXT NOT NULL CHECK (length(trim(first_name)) > 0),
    middle_name    TEXT NOT NULL DEFAULT '',
    admission_year INTEGER NOT NULL CHECK (admission_year BETWEEN 2000 AND 2026),
    study_form     TEXT NOT NULL CHECK (study_form IN ('дневная', 'вечерняя', 'заочная')),
    group_id       INTEGER NOT NULL REFERENCES "groups"(id)
);
CREATE INDEX idx_students_last_name ON students(last_name);
CREATE TABLE disciplines (
    id   INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);
CREATE TABLE curriculum (
    id            INTEGER PRIMARY KEY,
    specialty_id  INTEGER NOT NULL REFERENCES specialties(id),
    discipline_id INTEGER NOT NULL REFERENCES disciplines(id),
    semester      INTEGER NOT NULL CHECK (semester BETWEEN 1 AND 12),
    hours         INTEGER NOT NULL CHECK (hours > 0),
    report_form   TEXT NOT NULL CHECK (report_form IN ('экзамен', 'зачёт')),
    UNIQUE (specialty_id, discipline_id, semester)
);
CREATE TABLE grades (
    id            INTEGER PRIMARY KEY,
    year          INTEGER NOT NULL CHECK (year BETWEEN 2000 AND 2100),
    semester      INTEGER NOT NULL CHECK (semester BETWEEN 1 AND 12),
    student_id    INTEGER NOT NULL REFERENCES students(id),
    discipline_id INTEGER NOT NULL REFERENCES disciplines(id),
    grade         TEXT NOT NULL CHECK (grade IN ('2', '3', '4', '5', 'зачёт', 'незачёт')), note TEXT NOT NULL DEFAULT '',
    UNIQUE (student_id, discipline_id, semester)
);
CREATE INDEX idx_grades_student ON grades(student_id);
CREATE TABLE users (
    id            INTEGER PRIMARY KEY,
    login         TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    salt          TEXT NOT NULL,
    role          TEXT NOT NULL CHECK (role IN ('dean', 'teacher'))
);
CREATE TABLE login_attempts (
    login        TEXT PRIMARY KEY,
    failures     INTEGER NOT NULL DEFAULT 0,
    locked_until TEXT
);
CREATE TABLE event_log (
    id      INTEGER PRIMARY KEY,
    ts      TEXT NOT NULL,
    login   TEXT,
    event   TEXT NOT NULL,
    details TEXT
);
CREATE INDEX idx_grades_discipline ON grades(discipline_id);
