from sqlalchemy import Column, Integer, String, Float
from database import Base


# Create Student table
class Student(Base):

    __tablename__ = "students"

    # Define table columns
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