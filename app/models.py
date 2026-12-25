from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Metro(Base):
    __tablename__ = "metros"

    cbsa_code: Mapped[str] = mapped_column(String(5), primary_key=True)
    name: Mapped[str] = mapped_column(unique=True)
    state: Mapped[str] = mapped_column(String(2), index=True)
    cbsa_title: Mapped[str]