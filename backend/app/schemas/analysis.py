
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


# Data accepted when creating an analysis
class AnalysisCreate(BaseModel):
    project_name: str | None = Field(
        default=None,
        max_length=255,
    )

    pom_file_name: str = Field(
        min_length=1,
        max_length=255,
    )


# Data returned when an analysis is retrieved
class AnalysisResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    analysis_id: int
    project_name: str | None
    pom_file_name: str
    analysis_status: str
    started_at: datetime | None
    completed_at: datetime | None
    error_message: str | None
