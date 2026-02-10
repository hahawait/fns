import uuid

from sqlalchemy import BigInteger, ForeignKey, Index, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from infra.db.postgresql.models.base import BaseORM


class CheckORM(BaseORM):
    """Факт проверки контрагента. Используется для подсчёта дневного лимита."""

    __tablename__ = "checks"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.id"), nullable=False
    )
    inn: Mapped[str] = mapped_column(String(12), nullable=False)
    check_type: Mapped[str] = mapped_column(String(20), nullable=False)

    __table_args__ = (
        Index("ix_checks_user_inn_created", "user_id", "inn", "created_at"),
    )
