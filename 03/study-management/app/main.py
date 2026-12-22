''' made with
Python 3.10.11
pip 26.3.1 from ... (python 3.10)

fastapi==0.159.1
uvicorn==0.54.0
httpx==0.28.1
'''

import json
import os
import sqlite3
from datetime import datetime
from typing import Any
from uuid import uuid4

import httpx
from fastapi import FastAPI, HTTPException, Response, status

from .database import get_connection, init_database
from .schemas import StudyCreate

ANALYSIS_SERVICE_URL = os.getenv('ANALYSIS_SERVICE_URL')
ANALYSIS_TIMEOUT_SECONDS = float(os.getenv('ANALYSIS_TIMEOUT_SECONDS'))

app = FastAPI()

# origins = [
# 	'*'
# ]

# app.add_middleware(
# 	CORSMiddleware,
# 	allow_origins=origins,
# 	allow_credentials=True,
# 	allow_methods=['*'],
# 	allow_headers=['*'],
# )

@app.on_event('startup')
def on_startup():
	init_database()

@app.get('/health')
def health():
	return {'status': 'ok', 'service': 'study-management'}


def row_to_study(row: sqlite3.Row):
	return {
		key: row[key]
		for key in row.keys()
	}

def row_to_result(row: sqlite3.Row):
	try:
		result_json = json.loads(row['result_json'])
	except json.JSONDecodeError:
		result_json = {'error': 'result is not valid JSON'}

	return {
		'result_id'  : row['result_id'],
		'study_id'   : row['study_id'],
		'created_at' : row['created_at'],
		'result_json': result_json,
	}


@app.post('/studies')
def create_study(study: StudyCreate):
	study_id = uuid4().hex

	try:
		with get_connection() as connection:
			connection.execute(
				'''
				INSERT INTO studies (
					  study_id
					, study_uid
					, patient_name
					, study_date
					, modality
					, body_part
					, age_at_scan
					, weight_kg
				) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
				''',
				(
					  study_id
					, study.study_uid
					, study.patient_name
					, study.study_date.isoformat()
					, study.modality
					, study.body_part
					, study.age_at_scan
					, study.weight_kg
				),
			)
			row = connection.execute(
				'SELECT * FROM studies WHERE study_id = ?', (study_id,)
			).fetchone()
	except Exception as e:
		return {'error': 'cant insert data', 'info': repr(e)}

	return row_to_study(row)


@app.get('/studies')
def get_studies():
	with get_connection() as connection:
		rows = connection.execute(
			'SELECT * FROM studies ORDER BY study_date DESC, study_id'
		).fetchall()
	return [row_to_study(row) for row in rows]


@app.delete('/studies/{study_id}')
def delete_study(study_id: str):
	with get_connection() as connection:
		cursor = connection.execute(
			'DELETE FROM studies WHERE study_id = ?', (study_id,)
		)
		if cursor.rowcount == 0:
			raise HTTPException(status_code=404, detail='id not found')
	return Response(status_code=status.HTTP_204_NO_CONTENT)


TEST_DAT = {
	 'content': b'DCMbbbbbbbbbbbbbb'
	,'headers': {
		'Content-Type': 'application/octet-stream'
	}
}

@app.post('/studies/{study_id}/analysis')
async def run_analysis(study_id: str):
	with get_connection() as connection:
		study = connection.execute(
			'SELECT study_id FROM studies WHERE study_id = ?', (study_id,)
		).fetchone()

	if study is None:
		raise HTTPException(status_code=404, detail='study id not found')

	try:
		async with httpx.AsyncClient(timeout=ANALYSIS_TIMEOUT_SECONDS) as client:
			response = await client.post(
				  f'{ANALYSIS_SERVICE_URL}/analyze'
				, **TEST_DAT
			)
			response.raise_for_status()
			analysis_payload = response.json()
	except:
		raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY)

	result_id = uuid4().hex
	created_at = datetime.utcnow().isoformat()

	with get_connection() as connection:
		connection.execute(
			'''
			INSERT INTO analysis_results (
				  result_id
				, study_id
				, created_at
				, result_json
			) VALUES (?, ?, ?, ?)
			''',
			(
				  result_id
				, study_id
				, created_at
				, json.dumps(analysis_payload, ensure_ascii=False)
			),
		)

	return {
		'result_id'  : result_id,
		'study_id'   : study_id,
		'created_at' : created_at,
		'result_json': analysis_payload,
	}


@app.get('/analysis-results')
def get_analysis_results():
	with get_connection() as connection:
		rows = connection.execute(
			'SELECT * FROM analysis_results ORDER BY created_at DESC, result_id'
		).fetchall()
	return [row_to_result(row) for row in rows]


@app.delete('/analysis-results/{result_id}')
def delete_analysis_result(result_id: str):
	with get_connection() as connection:
		cursor = connection.execute(
			'DELETE FROM analysis_results WHERE result_id = ?', (result_id,)
		)
		if cursor.rowcount == 0:
			raise HTTPException(status_code=404, detail='id not found')
	return Response(status_code=status.HTTP_204_NO_CONTENT)
