from collections import Counter
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.user import User
from app.models.analysis import Analysis
from app.models.job import Job
from app.api.deps import get_current_user

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/stats")
def get_stats(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    analyses = (
        db.query(Analysis)
        .filter(Analysis.user_id == current_user.id)
        .order_by(Analysis.created_at.desc())
        .all()
    )

    total_analyses = len(analyses)
    avg_score = round(sum(a.overall_score for a in analyses) / total_analyses, 1) if total_analyses else 0.0

    missing_counter: Counter = Counter()
    for a in analyses:
        for skill in (a.missing_skills or []):
            missing_counter[skill] += 1
    most_common_missing = missing_counter.most_common(1)[0][0] if missing_counter else None

    role_counter: Counter = Counter()
    for a in analyses:
        for role in (a.recommended_roles or []):
            role_counter[role["role"]] += role.get("match_percentage", 0)
    recommended_role = max(role_counter, key=role_counter.get) if role_counter else None

    recent = []
    for a in analyses[:10]:
        job = db.query(Job).filter(Job.id == a.job_id).first()
        recent.append({
            "analysis_id": a.id,
            "job_title": job.title if job else "Unknown",
            "company": job.company if job else None,
            "match_score": a.overall_score,
            "ats_score": a.ats_score,
            "date": a.created_at,
        })

    trend = [{"date": a.created_at, "score": a.overall_score} for a in reversed(analyses)]

    return {
        "total_analyses": total_analyses,
        "average_match_score": avg_score,
        "most_common_missing_skill": most_common_missing,
        "recommended_role": recommended_role,
        "recent_analyses": recent,
        "score_trend": trend,
    }
