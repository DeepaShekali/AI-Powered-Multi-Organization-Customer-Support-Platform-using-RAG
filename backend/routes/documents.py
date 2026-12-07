
from fastapi import (
    APIRouter,
    UploadFile,
    File,
    HTTPException,
    Depends
)

from pathlib import Path
import shutil
import uuid

from pypdf import PdfReader

from backend.services.ingestion import ingest_document
from backend.services.vector_store import vector_store

from backend.utils.security import (
    get_current_user,
    require_admin
)


router = APIRouter()

UPLOAD_DIR = Path("documents")

MAX_FILE_SIZE = 10 * 1024 * 1024


# ADMIN ONLY: Upload PDF
@router.post("/upload")
def upload_document(
    file: UploadFile = File(...),
    current_user=Depends(require_admin)
):

    if not file.filename or Path(file.filename).suffix.lower() != ".pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    organization_id = str(current_user.organization_id)

    organization_folder = UPLOAD_DIR / organization_id
    organization_folder.mkdir(parents=True, exist_ok=True)

    filename = f"{uuid.uuid4()}.pdf"
    file_path = organization_folder / filename

    try:

        file.file.seek(0, 2)
        file_size = file.file.tell()
        file.file.seek(0)

        if file_size > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="PDF must be smaller than 10 MB"
            )

        if file_size == 0:
            raise HTTPException(
                status_code=400,
                detail="Uploaded PDF is empty"
            )

        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        reader = PdfReader(str(file_path))

        if len(reader.pages) == 0:
            raise HTTPException(
                status_code=400,
                detail="PDF contains no pages"
            )

        total_chunks = ingest_document(
            str(file_path),
            organization_id
        )

    except HTTPException:
        file_path.unlink(missing_ok=True)
        raise

    except Exception:
        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=500,
            detail="PDF upload or processing failed"
        )

    finally:
        file.file.close()

    return {
        "message": "PDF uploaded successfully",
        "filename": filename,
        "organization_id": organization_id,
        "total_chunks": total_chunks
    }


# ADMIN AND MEMBERS: List organization documents
@router.get("/")
def list_documents(
    current_user=Depends(get_current_user)
):

    organization_id = str(current_user.organization_id)

    organization_folder = UPLOAD_DIR / organization_id

    if not organization_folder.exists():
        return {"documents": []}

    documents = []

    for file_path in organization_folder.glob("*.pdf"):

        documents.append({
            "filename": file_path.name,
            "size_bytes": file_path.stat().st_size
        })

    return {
        "organization_id": organization_id,
        "documents": documents
    }


# ADMIN ONLY: Delete PDF
@router.delete("/{filename}")
def delete_document(
    filename: str,
    current_user=Depends(require_admin)
):

    if (
        Path(filename).name != filename
        or Path(filename).suffix.lower() != ".pdf"
    ):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF filename"
        )

    organization_id = str(current_user.organization_id)

    organization_folder = UPLOAD_DIR / organization_id

    file_path = organization_folder / filename

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    try:

        vector_store.delete(
            where={
                "$and": [
                    {"organization_id": organization_id},
                    {"source": str(file_path)}
                ]
            }
        )

        file_path.unlink()

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Document deletion failed"
        )

    return {
        "message": "Document deleted successfully",
        "filename": filename
    }
