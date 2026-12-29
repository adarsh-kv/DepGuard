
from pathlib import Path
from uuid import uuid4

from defusedxml import ElementTree
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import AnalysisRun, Dependency
from app.services.pom_parser import extract_direct_dependencies


router = APIRouter(
    prefix="/api/upload",
    tags=["Maven Upload"],
)

UPLOAD_DIR = Path(__file__).resolve().parents[2] / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = 5 * 1024 * 1024
MAVEN_NAMESPACE = "http://maven.apache.org/POM/4.0.0"


@router.post("/pom")
async def upload_pom(
    file: UploadFile = File(...),
    project_name: str | None = Form(default=None),
    db: Session = Depends(get_db),
):
    saved_path = None

    # 1. Validate filename
    original_filename = (file.filename or "").replace("\\", "/").rsplit("/", 1)[-1]

    if original_filename != "pom.xml":
        raise HTTPException(
            status_code=400,
            detail="Please upload a file named pom.xml.",
        )

    # 2. Read and validate file size
    content = await file.read(MAX_FILE_SIZE + 1)

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds the 5 MB limit.",
        )

    if not content.strip():
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is empty.",
        )

    # 3. Validate XML and Maven project root
    try:
        root = ElementTree.fromstring(content)
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Invalid XML file.",
        )

    namespace = ""

    if root.tag.startswith("{"):
        namespace = root.tag[1:].split("}", 1)[0]

    local_name = root.tag.rsplit("}", 1)[-1]

    if (
        local_name != "project"
        or namespace not in ("", MAVEN_NAMESPACE)
    ):
        raise HTTPException(
            status_code=400,
            detail="The XML file is not a supported Maven pom.xml.",
        )

    # 4. Save uploaded POM using a unique filename
    saved_filename = f"{uuid4().hex}_pom.xml"
    saved_path = UPLOAD_DIR / saved_filename

    saved_path.write_bytes(content)

    # 5. Extract direct dependencies
    try:
        extracted_dependencies = extract_direct_dependencies(saved_path)
    except Exception:
        saved_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=400,
            detail="Could not extract dependencies from the Maven POM.",
        )

    # 6. Save analysis and dependencies in MySQL
    try:
        analysis = AnalysisRun(
            project_name=project_name,
            pom_file_name=saved_filename,
            analysis_status="PENDING",
        )

        db.add(analysis)
        db.flush()

        dependency_records = []

        for item in extracted_dependencies:
            dependency = Dependency(
                analysis_id=analysis.analysis_id,
                group_id=item["group_id"],
                artifact_id=item["artifact_id"],
                version=item["version"],
                scope=item["scope"],
                classifier=item["classifier"],
                dependency_type=item["type"],
                is_direct=True,
                dependency_depth=0,
            )

            db.add(dependency)
            dependency_records.append(dependency)

        # Direct extraction and database storage completed
        analysis.analysis_status = "COMPLETED"

        db.commit()
        db.refresh(analysis)

    except SQLAlchemyError:
        db.rollback()

        if saved_path:
            saved_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=500,
            detail="Could not save the analysis and dependencies to the database.",
        )

    # 7. Prepare warnings for the API response
    warnings = []

    for item in extracted_dependencies:
        coordinate = f"{item['group_id']}:{item['artifact_id']}"

        if item["version"] is None:
            warnings.append(
                f"{coordinate}: No explicit version was found. "
                "The version may be inherited or managed by Maven."
            )

        if item["property_resolution_incomplete"]:
            warnings.append(
                f"{coordinate}: One or more Maven properties could not be resolved."
            )

    # 8. Return analysis details
    return {
        "message": "Maven POM analysed and saved successfully.",
        "analysis_id": analysis.analysis_id,
        "project_name": analysis.project_name,
        "analysis_status": analysis.analysis_status,
        "original_filename": original_filename,
        "saved_filename": saved_filename,
        "file_size_bytes": len(content),
        "dependency_count": len(dependency_records),
        "dependencies": [
            {
                "dependency_id": dependency.dependency_id,
                "group_id": dependency.group_id,
                "artifact_id": dependency.artifact_id,
                "version": dependency.version,
                "scope": dependency.scope,
                "classifier": dependency.classifier,
                "dependency_type": dependency.dependency_type,
                "is_direct": dependency.is_direct,
                "dependency_depth": dependency.dependency_depth,
            }
            for dependency in dependency_records
        ],
        "warnings": warnings,
    }
