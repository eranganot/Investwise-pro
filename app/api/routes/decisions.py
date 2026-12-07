"""The decision journal (PR 176.2): what each accepted card did, and whether it worked."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import acting_user
from app.core.database import get_session
from app.models.tables import User

router = APIRouter(prefix="/api/v1/decisions", tags=["decisions"])


@router.get("/scorecard")
async def decision_scorecard(days: int = Query(90, ge=7, le=730),
                             session: AsyncSession = Depends(get_session),
                             user: User = Depends(acting_user)) -> dict:
    """READ-ONLY. Per card family: decisions, turnover, tax and value added at
    +5/+20/+60 trading days against not making them; the best and worst five."""
    from app.services.decision_journal import scorecard_for
    return await scorecard_for(session, user, days=days)


@router.get("")
async def list_decisions(limit: int = Query(50, ge=1, le=500),
                         session: AsyncSession = Depends(get_session),
                         user: User = Depends(acting_user)) -> dict:
    """READ-ONLY. The newest decisions with their legs and scores."""
    from sqlalchemy import desc, select

    from app.models.tables import Decision
    rows = (await session.execute(select(Decision).where(
        Decision.subject == getattr(user, "email", None)).order_by(
        desc(Decision.decided_at)).limit(limit))).scalars().all()
    return {"count": len(rows), "decisions": [{
        "id": str(r.id), "decided_at": r.decided_at.isoformat() if r.decided_at else None,
        "card_id": r.card_id, "kind": r.kind, "family": r.family, "title": r.title,
        "reason": r.reason, "plan_version": r.plan_version, "legs": r.legs or [],
        "scores": r.scores or {}} for r in rows]}
