from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from database import Base


# Student Table
class Student(Base):

    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))
    age = Column(Integer)
    course = Column(String(100))
    city = Column(String(100))
    marks = Column(Float)
    email = Column(String(100))
    phone = Column(String(15))
    gender = Column(String(20))
    address = Column(String(200))

    # Foreign Key: Identifies the owner of each student record
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    # Relationship with User table
    owner = relationship("User", back_populates="students")


# User Registration Table
class User(Base):

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False)
    gmail = Column(String(150), unique=True, nullable=False)
    gender = Column(String(20), nullable=False)
    password = Column(String(255), nullable=False)

    # One user can have multiple student records
    students = relationship("Student", back_populates="owner")