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