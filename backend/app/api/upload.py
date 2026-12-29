
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, File, HTTPException, UploadFile


router = APIRouter(
    prefix="/api/upload",
    tags=["Maven Upload"],
)

# backend/uploads directory
UPLOAD_DIR = Path(__file__).resolve().parents[2] / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB


@router.post("/pom")
async def upload_pom(file: UploadFile = File(...)):
    # Validate filename
    if not file.filename or Path(file.filename).name != "pom.xml":
        raise HTTPException(
            status_code=400,
            detail="Please upload a file named pom.xml.",
        )

    # Validate file extension
    if Path(file.filename).suffix.lower() != ".xml":
        raise HTTPException(
            status_code=400,
            detail="Only XML files are accepted.",
        )

    # Read file with size limit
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

    # Check that it is well-formed XML
    from defusedxml import ElementTree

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

    if local_name != "project" or namespace not in (
        "",
        "http://maven.apache.org/POM/4.0.0",
    ):
        raise HTTPException(
            status_code=400,
            detail="The XML file is not a supported Maven pom.xml.",
        )

    # Generate a unique server-side filename
    saved_filename = f"{uuid4().hex}_pom.xml"
    saved_path = UPLOAD_DIR / saved_filename

    saved_path.write_bytes(content)

    return {
        "message": "Maven pom.xml uploaded successfully.",
        "original_filename": "pom.xml",
        "saved_filename": saved_filename,
        "file_size_bytes": len(content),
        "status": "uploaded",
    }
