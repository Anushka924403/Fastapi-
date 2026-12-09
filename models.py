from sqlalchemy import Column, Integer, String, Float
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


# User Registration Table
class User(Base):

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False)
    gmail = Column(String(150), unique=True, nullable=False)
    gender = Column(String(20), nullable=False)
    password = Column(String(255), nullable=False)
    