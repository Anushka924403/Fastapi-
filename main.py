from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
import pandas as pd

from fastapi import UploadFile, File, HTTPException
from database import engine, Base, get_db
import models

# Create database tables automatically
Base.metadata.create_all(bind=engine)

# Create FastAPI application
app = FastAPI()


# Home API
@app.get("/")
def home():
    return {"message": "Student Management API is running!"}


# Test database connection
@app.get("/test-db")
def test_database(db: Session = Depends(get_db)):
    return {"message": "Database connected successfully!"}

from pydantic import BaseModel

# Student input structure
class StudentCreate(BaseModel):
    name: str
    age: int
    course: str
    city: str
    marks: float
    email: str
    phone: str
    gender: str
    address: str



# POST API - Add new student
@app.post("/students")
def add_student(student: StudentCreate, db: Session = Depends(get_db)):

    # Create new student object
    new_student = models.Student(
    name=student.name,
    age=student.age,
    course=student.course,
    city=student.city,
    marks=student.marks,
    email=student.email,
    phone=student.phone,
    gender=student.gender,
    address=student.address
)
     

    # Insert student into database
    db.add(new_student)

    # Save changes
    db.commit()

    # Refresh to get generated student ID
    db.refresh(new_student)

    return {
        "message": "Student added successfully",
        "student_id": new_student.id,
        "name": new_student.name
    }

# GET API - Display all students
@app.get("/students")
def get_students(db: Session = Depends(get_db)):

    # Fetch all student records
    students = db.query(models.Student).all()

    return students

# GET API - Search student by ID
@app.get("/students/{student_id}")
def get_student(student_id: int, db: Session = Depends(get_db)):

    # Search student in database
    student = db.query(models.Student).filter(
        models.Student.id == student_id
    ).first()

    # Check if student exists
    if student is None:
        return {"message": "Student not found"}

    return student

# PUT API - Update student details
@app.put("/students/{student_id}")
def update_student(
    student_id: int,
    student: StudentCreate,
    db: Session = Depends(get_db)
):

    # Find student by ID
    existing_student = db.query(models.Student).filter(
        models.Student.id == student_id
    ).first()

    # Check if student exists
    if existing_student is None:
        return {"message": "Student not found"}

    # Update student details
    existing_student.name = student.name
    existing_student.age = student.age
    existing_student.course = student.course
    existing_student.city = student.city
    existing_student.marks = student.marks
    existing_student.email = student.email
    existing_student.phone = student.phone
    existing_student.gender = student.gender
    existing_student.address = student.address

    # Save updated data
    db.commit()

    return {"message": "Student updated successfully"}

# DELETE API - Delete student
@app.delete("/students/{student_id}")
def delete_student(student_id: int, db: Session = Depends(get_db)):

    # Find student by ID
    student = db.query(models.Student).filter(
        models.Student.id == student_id
    ).first()

    # Check if student exists
    if student is None:
        return {"message": "Student not found"}

    # Delete student
    db.delete(student)

    # Save changes
    db.commit()

    return {"message": "Student deleted successfully"}

# API to upload Excel file and insert records into database

# POST API - Upload Excel file

@app.post("/upload-excel")
async def upload_excel(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    # Check Excel file extension
    if not file.filename.endswith((".xlsx", ".xls")):
        raise HTTPException(
            status_code=400,
            detail="Please upload an Excel file"
        )

    try:
        # Read Excel file
        df = pd.read_excel(file.file)

        # Required columns
        required_columns = [
            "id", "name", "age", "course", "city",
            "marks", "email", "phone", "gender", "address"
        ]

        # Check columns
        if not all(col in df.columns for col in required_columns):
            raise HTTPException(
                status_code=400,
                detail="Excel columns do not match"
            )

        # Check empty values
        if df[required_columns].isnull().any().any():
            raise HTTPException(
                status_code=400,
                detail="Excel contains empty values"
            )

        # Convert Excel data into dictionaries
        records = df.to_dict(orient="records")

        # Insert records into database
        for row in records:

            student = models.Student(
                name=row["name"],
                age=int(row["age"]),
                course=row["course"],
                city=row["city"],
                marks=float(row["marks"]),
                email=row["email"],
                phone=str(row["phone"]),
                gender=row["gender"],
                address=row["address"]
            )

            db.add(student)

        # Save records
        db.commit()

        return {
            "message": "Excel uploaded successfully!",
            "total_records": len(records)
        }

    except HTTPException:
        raise

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

    finally:
        file.file.close()

        