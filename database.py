from sqlalchemy import create_engine, Column, Integer, String, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Database file ka rasta
DATABASE_URL = "sqlite:///./smarthire.db"

# Engine setup
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

# Database se baat karne ke liye session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Table banane ke liye base class
Base = declarative_base()

# Candidate Table ka structure
class Candidate(Base):
    __tablename__ = "candidates"

    id = Column(Integer, primary_key=True, index=True)
    candidate_name = Column(String)
    candidate_email = Column(String, nullable=True)
    score = Column(Integer)
    reasoning = Column(Text)
    email_status = Column(String, default="Pending Approval")
    email_draft = Column(Text, nullable=True)