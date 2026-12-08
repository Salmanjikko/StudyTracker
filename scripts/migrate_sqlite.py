"""Compare StudyTracker schemas and apply the reviewed Lab 8 migrations."""
import argparse
from contextlib import closing
from pathlib import Path
import re
import sqlite3

DB_DIR = Path(__file__).resolve().parents[1] / "db"
SQL_TOKEN = re.compile(r"""'(?:''|[^'])*'|"(?:""|[^"])*"|\w+|[^\s]""")


def schema(db):
    rows = db.execute(
        "SELECT type, name, sql FROM sqlite_schema "
        "WHERE sql IS NOT NULL AND name NOT GLOB 'sqlite_*'"
    )
    return {(kind, name): SQL_TOKEN.findall(sql) for kind, name, sql in rows}


def show_differences(current, expected):
    for key in sorted(current.keys() | expected.keys()):
        if current.get(key) != expected.get(key):
            print(f"  Difference: {key[0]} {key[1]}")


def apply_migration(db, filename):
    text = (DB_DIR / "migrations" / filename).read_text(encoding="utf-8").strip()
    if not text.startswith("BEGIN;") or not text.endswith("COMMIT;"):
        raise ValueError(f"Expected BEGIN and COMMIT in {filename}")
    # Execute the single DDL statement inside this script's transaction.
    db.execute(text.removeprefix("BEGIN;").removesuffix("COMMIT;").strip())
    print(f"Executed: {filename}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    parser.add_argument("--check", action="store_true", help="Compare schemas in read-only mode")
    args = parser.parse_args()

    with closing(sqlite3.connect(":memory:")) as reference:
        reference.executescript(
            (DB_DIR / "schema" / "studytracker.sql").read_text(encoding="utf-8")
        )
        expected = schema(reference)

    mode = "ro" if args.check else "rw"
    uri = f"{args.database.resolve().as_uri()}?mode={mode}"
    with closing(sqlite3.connect(uri, uri=True, isolation_level=None)) as db:
        if not args.check:
            db.execute("BEGIN IMMEDIATE")

        current = schema(db)
        print(f"Schema before: {'MATCH' if current == expected else 'DIFFERENT'}")
        show_differences(current, expected)
        if args.check:
            return 0 if current == expected else 1

        if current != expected:
            columns = {row[1] for row in db.execute("PRAGMA table_info(grades)")}
            indexes = {row[1] for row in db.execute("PRAGMA index_list(grades)")}
            if "note" not in columns:
                apply_migration(db, "001_add_grade_note.sql")
            if "idx_grades_discipline" not in indexes:
                apply_migration(db, "002_add_grades_discipline_index.sql")

        actual = schema(db)
        if actual != expected:
            show_differences(actual, expected)
            raise RuntimeError("Unexpected schema differences. Migration rolled back.")
        if db.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise RuntimeError("Integrity check failed. Migration rolled back.")

        db.execute("COMMIT")
        print("Schema after: MATCH")
        print("Integrity check: ok")
        print("Grades:", db.execute("SELECT COUNT(*) FROM grades").fetchone()[0])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
