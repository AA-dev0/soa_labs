import os
import sqlite3
from contextlib import contextmanager

DB_PATH = os.getenv("DB_PATH")

@contextmanager
def get_connection():
	dir_path = os.path.dirname(DB_PATH)
	if not os.path.exists(dir_path):
		os.makedirs(dir_path)

	connection = sqlite3.connect(DB_PATH, timeout=10)
	connection.row_factory = sqlite3.Row
	connection.execute("PRAGMA foreign_keys = ON")
	try:
		yield connection
		connection.commit()
	except Exception:
		connection.rollback()
		raise
	finally:
		connection.close()


def init_database():
	with get_connection() as connection:
		connection.executescript(
			"""
			CREATE TABLE IF NOT EXISTS studies (
				study_id     TEXT PRIMARY KEY,
				study_uid    TEXT NOT NULL UNIQUE,
				patient_name TEXT NOT NULL,
				study_date   TEXT NOT NULL,
				modality     TEXT NOT NULL,
				body_part    TEXT NOT NULL,
				age_at_scan  REAL NOT NULL,
				weight_kg    REAL NOT NULL
			);

			CREATE TABLE IF NOT EXISTS analysis_results (
				result_id   TEXT PRIMARY KEY,
				study_id    TEXT NOT NULL,
				created_at  TEXT NOT NULL,
				result_json TEXT NOT NULL,
				FOREIGN KEY (study_id)
					REFERENCES studies (study_id)
					ON DELETE CASCADE
			);

			CREATE INDEX IF NOT EXISTS idx_analysis_results_study_id
				ON analysis_results (study_id);
			"""
		)
