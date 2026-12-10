import re
from fastapi import (
    FastAPI, Depends, HTTPException,
    UploadFile, File
)
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime, timedelta, timezone
from pwdlib import PasswordHash

import pandas as pd
import jwt

from database import engine, Base, get_db
import models




# Configuration

SECRET_KEY = "my-secret-key-12345"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

security = HTTPBearer()

Base.metadata.create_all(bind=engine)

app = FastAPI()

password_hash = PasswordHash.recommended()


# Input Models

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


class UserCreate(BaseModel):
    username: str
    gmail: str
    gender: str
    password: str


class LoginRequest(BaseModel):
    username_or_gmail: str
    password: str


# JWT Token Generation

def create_access_token(data: dict):

    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    to_encode.update({"exp": expire})

    token = jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return token


# JWT Token Verification

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):

    token = credentials.credentials

    try:

        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        username = payload.get("sub")

        if username is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid token"
            )

    except jwt.ExpiredSignatureError:

        raise HTTPException(
            status_code=401,
            detail="Token has expired"
        )

    except jwt.InvalidTokenError:

        raise HTTPException(
            status_code=401,
            detail="Invalid token"
        )

    current_user = db.query(models.User).filter(
        models.User.username == username
    ).first()

    if current_user is None:
        raise HTTPException(
            status_code=401,
            detail="User not found"
        )

    return current_user


# Home API

@app.get("/")
def home():

    return {
        "message": "Student Management API is running!"
    }


# Database Test API

@app.get("/test-db")
def test_database(db: Session = Depends(get_db)):

    return {
        "message": "Database connected successfully!"
    }


# User Registration API

@app.post("/register")
def register_user(
    user: UserCreate,
    db: Session = Depends(get_db)
):

    username = user.username.strip()
    gmail = user.gmail.strip().lower()
    password = user.password

    # Username validation
    if not username:
        raise HTTPException(
            status_code=400,
            detail="Username cannot be empty"
        )

    # Gmail validation
    if not gmail.endswith("@gmail.com"):
        raise HTTPException(
            status_code=400,
            detail="Please enter a valid Gmail"
        )

    # Password validation
    if len(password) < 8:
        raise HTTPException(
            status_code=400,
            detail="Password must contain at least 8 characters"
        )

    if not re.search(r"[A-Z]", password):
        raise HTTPException(
            status_code=400,
            detail="Password must contain an uppercase letter"
        )

    if not re.search(r"[a-z]", password):
        raise HTTPException(
            status_code=400,
            detail="Password must contain a lowercase letter"
        )

    if not re.search(r"[0-9]", password):
        raise HTTPException(
            status_code=400,
            detail="Password must contain a number"
        )

    if not re.search(r"[^A-Za-z0-9]", password):
        raise HTTPException(
            status_code=400,
            detail="Password must contain a special character"
        )

    # Check if username already exists
    existing_user = db.query(models.User).filter(
        models.User.username == username
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Username already exists"
        )

    # Check if Gmail already exists
    existing_gmail = db.query(models.User).filter(
        models.User.gmail == gmail
    ).first()

    if existing_gmail:
        raise HTTPException(
            status_code=400,
            detail="Gmail already registered"
        )

    # Hash password
    hashed_password = password_hash.hash(password)

    # Create new user
    new_user = models.User(
        username=username,
        gmail=gmail,
        gender=user.gender,
        password=hashed_password
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

    except Exception:
        db.rollback()

        raise HTTPException(
            status_code=400,
            detail="Registration failed"
        )

    return {
        "message": "Registration successful",
        "user_id": new_user.id,
        "username": new_user.username,
        "gmail": new_user.gmail
    }

# User Login API

@app.post("/login")
def login(
    user: LoginRequest,
    db: Session = Depends(get_db)
):

    existing_user = db.query(models.User).filter(
        (models.User.username == user.username_or_gmail) |
        (models.User.gmail == user.username_or_gmail)
    ).first()

    if not existing_user or not password_hash.verify(
        user.password,
        existing_user.password
    ):

        raise HTTPException(
            status_code=401,
            detail="Wrong credentials"
        )

    access_token = create_access_token(
        data={"sub": existing_user.username}
    )

    return {
        "message": "Login successful",
        "access_token": access_token,
        "token_type": "bearer"
    }


# Add Student API

@app.post("/students")
def add_student(
    student: StudentCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    new_student = models.Student(
    name=student.name,
    age=student.age,
    course=student.course,
    city=student.city,
    marks=student.marks,
    email=student.email,
    phone=student.phone,
    gender=student.gender,
    address=student.address,
    user_id=current_user.id
)

    db.add(new_student)
    db.commit()
    db.refresh(new_student)

    return {
        "message": "Student added successfully",
        "student_id": new_student.id,
        "name": new_student.name
    }


# Get All Students API

@app.get("/students")
def get_students(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    students = db.query(models.Student).all()

    return students


# Get Student By ID API

@app.get("/students/{student_id}")
def get_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    student = db.query(models.Student).filter(
        models.Student.id == student_id
    ).first()

    if student is None:
        return {
            "message": "Student not found"
        }

    return student


# Update Student API

@app.put("/students/{student_id}")
def update_student(
    student_id: int,
    student: StudentCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    existing_student = db.query(models.Student).filter(
    models.Student.id == student_id,
    models.Student.user_id == current_user.id
    ).first()

    if existing_student is None:
        return {
            "message": "Student not found"
        }

    existing_student.name = student.name
    existing_student.age = student.age
    existing_student.course = student.course
    existing_student.city = student.city
    existing_student.marks = student.marks
    existing_student.email = student.email
    existing_student.phone = student.phone
    existing_student.gender = student.gender
    existing_student.address = student.address

    db.commit()

    return {
        "message": "Student updated successfully"
    }


# Delete Student API

@app.delete("/students/{student_id}")
def delete_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    student = db.query(models.Student).filter(
    models.Student.id == student_id,
    models.Student.user_id == current_user.id
    ).first()

    if student is None:
        return {
            "message": "Student not found"
        }

    db.delete(student)
    db.commit()

    return {
        "message": "Student deleted successfully"
    }


# Upload Excel API

@app.post("/upload-excel")
def upload_excel(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    if not file.filename.endswith((".xlsx", ".xls")):

        raise HTTPException(
            status_code=400,
            detail="Please upload an Excel file"
        )

    try:

        df = pd.read_excel(file.file)

        required_columns = [
            "name", "age", "course", "city",
            "marks", "email", "phone", "gender", "address"
        ]

        if not all(col in df.columns for col in required_columns):

            raise HTTPException(
                status_code=400,
                detail="Excel columns do not match"
            )

        if df[required_columns].isnull().any().any():

            raise HTTPException(
                status_code=400,
                detail="Excel contains empty values"
            )

        records = df.to_dict(orient="records")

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
            address=row["address"],
            user_id=current_user.id
          )
            
            db.add(student)

        db.commit()

        return {
            "message": "Excel uploaded successfully!",
            "total_records": len(records)
        }

    except HTTPException:

        raise

    except Exception as e:

        db.rollback()

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    finally:

        file.file.close()