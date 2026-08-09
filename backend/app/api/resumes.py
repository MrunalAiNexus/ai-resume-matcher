from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.user import User
from app.models.resume import Resume
from app.schemas.resume import ResumeOut, ResumeDetailOut
from app.api.deps import get_current_user
from app.core.config import get_settings
from app.services.resume_parser import (
    extract_text_from_pdf, extract_text_from_docx, parse_resume, ResumeParseError,
)

router = APIRouter(prefix="/api/resumes", tags=["resumes"])
settings = get_settings()


@router.post("/upload", response_model=ResumeDetailOut, status_code=201)
async def upload_resume(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    filename = file.filename or ""
    ext = filename.lower().rsplit(".", 1)[-1] if "." in filename else ""
    if ext not in ("pdf", "docx"):
        raise HTTPException(status_code=400, detail="Only PDF and DOCX files are supported.")

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")

    max_bytes = settings.max_upload_mb * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(status_code=400, detail=f"File exceeds the {settings.max_upload_mb}MB size limit.")

    try:
        text = extract_text_from_pdf(content) if ext == "pdf" else extract_text_from_docx(content)
    except ResumeParseError as exc:
        raise HTTPException(status_code=422, detail=str(exc))

    if not text or len(text.strip()) < 30:
        raise HTTPException(status_code=422, detail="Could not extract meaningful text from this file. It may be a scanned image or corrupted.")

    parsed = parse_resume(text)

    resume = Resume(
        user_id=current_user.id,
        filename=filename,
        extracted_text=text,
        parsed_data=parsed,
    )
    db.add(resume)
    db.commit()
    db.refresh(resume)
    return resume


@router.get("", response_model=list[ResumeOut])
def list_resumes(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return (
        db.query(Resume)
        .filter(Resume.user_id == current_user.id)
        .order_by(Resume.created_at.desc())
        .all()
    )


@router.get("/{resume_id}", response_model=ResumeDetailOut)
def get_resume(resume_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    resume = db.query(Resume).filter(Resume.id == resume_id, Resume.user_id == current_user.id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found.")
    return resume
