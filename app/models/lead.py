
from sqlalchemy import Column, Integer, String, Text, Float
from app.database import Base


class Lead(Base):
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(100), nullable=True)
    email = Column(String(150), unique=True, index=True, nullable=True)
    company = Column(String(150), nullable=True)

    requirements = Column(Text, nullable=True)
    budget = Column(String(100), nullable=True)
    timeline = Column(String(100), nullable=True)

    score = Column(Float, default=0)
    category = Column(String(20), default="Cold")

    status = Column(String(30), default="New")

    # AI qualification processing status
    qualification_status = Column(
        String(20),
        default="Pending",
        nullable=False
    )
