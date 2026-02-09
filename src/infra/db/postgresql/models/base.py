from datetime import datetime

from sqlalchemy import DateTime, func
from sqlalchemy.orm import DeclarativeBase, Mapped, declared_attr, mapped_column


class BaseORM(DeclarativeBase):
    __abstract__ = True

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    @declared_attr.directive
    def __tablename__(cls) -> str:
        name = cls.__name__.replace("ORM", "").lower()
        if name.endswith("y"):
            prepared = name[:-1] + "ies"
        elif name.endswith(("s", "ch", "sh", "x", "z")):
            prepared = name + "es"
        else:
            prepared = name + "s"
        return prepared.replace("ORM", "").lower()
