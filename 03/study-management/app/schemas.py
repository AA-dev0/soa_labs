from datetime import date
from typing import Any
from pydantic import BaseModel, Field


class StudyCreate(BaseModel):
	study_uid   : str   = Field(min_length=1, max_length=128)
	patient_name: str   = Field(min_length=1, max_length=256)
	study_date  : date
	modality    : str   = Field(min_length=1, max_length=32)
	body_part   : str   = Field(min_length=1, max_length=64)
	age_at_scan : float = Field(ge=0, le=150)
	weight_kg   : float = Field(gt=0, le=500)


class StudyResponse(BaseModel):
	study_id    : str
	study_uid   : str
	patient_name: str
	study_date  : date
	modality    : str
	body_part   : str
	age_at_scan : float
	weight_kg   : float


class AnalysisResultResponse(BaseModel):
	result_id  : str
	study_id   : str
	created_at : str
	status     : str
	result_json: dict[str, Any]
