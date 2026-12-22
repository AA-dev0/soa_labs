''' made with
Python 3.10.11
pip 26.3.1 from ... (python 3.10)

fastapi==0.159.1
uvicorn==0.54.0
httpx==0.28.1
'''

import asyncio
# from datetime import datetime
import time
from typing import Any

from random import random, randint

from fastapi import Body,FastAPI
# from fastapi.middleware.cors import CORSMiddleware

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

@app.get('/health')
def health():
	return {'status': 'ok', 'service': 'single-analysis'}


async def calc():
	names = ['C1', 'C2', 'C3', 'C4', 'C5', 'C6', 'C7', 'T1', 'T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'T8', 'T9', 'T10', 'T11', 'T12', 'L1', 'L2', 'L3', 'L4', 'L5']
	
	start = randint(2,6)
	delta = randint(12,17)
	visible_spine = names[start : start+delta]

	result = {}
	for part in visible_spine:
		v_min = randint(50,150)
		v_max = randint(150,350)
		v_avg = random()*(v_max - v_min) + v_min
		result[part] = {'min': v_min, 'max': v_max, 'avg': v_avg}

	await asyncio.sleep(0.5)
	return result

@app.post('/analyze')
async def analyze(
	data: bytes | None = Body(default=None, media_type='application/octet-stream')
):

	start_ns = time.perf_counter_ns()
	result = await calc()
	delta_ns = time.perf_counter_ns() - start_ns

	return {
		'status': 'OK',
		'time_delta_ns': delta_ns,
		# 'dt_utc': f'{datetime.utcnow():%Y.%m.%d %H:%M:%S%z}',
		'result': result,
	}
