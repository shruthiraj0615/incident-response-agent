from sqlalchemy import Column, Integer, String, Text
from database import Base

class Incident(Base):
    __tablename__ = "incidents"

    id = Column(Integer, primary_key=True, index=True)
    description = Column(Text, nullable=False)
    analysis = Column(Text, nullable=False)