from typing import Optional

from sqlalchemy.orm import Session

from app.models.status_history import StatusHistory


def log_status_change(
    db: Session,
    post_id: int,
    old_status: str,
    new_status: str,
    changed_by_id: Optional[int],
) -> None:
    if old_status == new_status:
        return
    db.add(
        StatusHistory(
            post_id=post_id,
            old_status=old_status,
            new_status=new_status,
            changed_by_id=changed_by_id,
        )
    )
