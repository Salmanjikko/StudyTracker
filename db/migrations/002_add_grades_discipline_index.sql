BEGIN;
CREATE INDEX idx_grades_discipline ON grades(discipline_id);
COMMIT;
