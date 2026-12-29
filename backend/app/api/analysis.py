
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import AnalysisRun
from app.schemas.analysis import AnalysisCreate, AnalysisResponse


router = APIRouter(
    prefix="/api/analyses",
    tags=["Analysis"],
)


# Create a new analysis record
@router.post("/", response_model=AnalysisResponse, status_code=201)
def create_analysis(
    analysis_data: AnalysisCreate,
    db: Session = Depends(get_db),
):
    try:
        new_analysis = AnalysisRun(
            project_name=analysis_data.project_name,
            pom_file_name=analysis_data.pom_file_name,
            analysis_status="PENDING",
        )

        db.add(new_analysis)
        db.commit()
        db.refresh(new_analysis)

        return new_analysis

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not create analysis record.",
        )


# Retrieve all analysis records
@router.get("/", response_model=list[AnalysisResponse])
def get_analyses(db: Session = Depends(get_db)):
    return (
        db.query(AnalysisRun)
        .order_by(AnalysisRun.analysis_id.desc())
        .all()
    )


# Retrieve one analysis by ID
@router.get("/{analysis_id}", response_model=AnalysisResponse)
def get_analysis(
    analysis_id: int,
    db: Session = Depends(get_db),
):
    analysis = db.query(AnalysisRun).filter(
        AnalysisRun.analysis_id == analysis_id
    ).first()

    if analysis is None:
        raise HTTPException(
            status_code=404,
            detail="Analysis record not found.",
        )

    return analysis
