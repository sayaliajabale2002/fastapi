from fastapi import FastAPI, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session, sessionmaker 
from sqlalchemy import create_engine,Column,Integer,String
from sqlalchemy.ext.declarative import declarative_base
from dotenv import load_dotenv
import os

load_dotenv()
DataBaseURL = os.getenv("DATABASE_URL")
app = FastAPI()

@app.get("/")
def home():
    return {"message": "this is home page"}

# sql part 

# databaseurl = "mysql+pymysql://root@127.0.0.1:3306/college"
# databaseurl = "mysql+pymysql://root:sayali07@127.0.0.1:3306/college"

engine = create_engine(DataBaseURL, echo=True)
localsession = sessionmaker(autocommit=False,autoflush=False,bind=engine)
base = declarative_base()

class Student_db(base):
    __tablename__ = "student"
    roll_no = Column(Integer, primary_key = True)
    name = Column(String)
    city= Column(String)
    marks = Column(Integer)
    # grade = Column(String)

base.metadata.create_all(bind = engine) 

    
# FastAPI
class Student_schema_fastapi(BaseModel):
    roll_no: int
    name: str
    city: str
    marks: int
    # grade: str
    class Config:
        # to get id 
        orm_mode = True

def getdata():
    db = localsession()
    try:
        yield db
    finally:
        db.close()

@app.post("/create_student")
def create_student(student: Student_schema_fastapi, db: Session=Depends(getdata)):
    student1 = Student_db(roll_no=student.roll_no,name=student.name,city=student.city,marks=student.marks)
    db.add(student1)
    db.commit()
    return student1

@app.get("/users")
def users(db: Session=Depends(getdata)):
    data = db.query(Student_db).all()
    return data 

@app.get("/user/{id}")
def user(roll_no: int, db: Session=Depends(getdata)):
    data = db.query(Student_db).filter(Student_db.roll_no == roll_no).first()
    return data

@app.delete("/user/{id}")
def user(roll_no: int, db: Session=Depends(getdata)):
    data = db.query(Student_db).filter(Student_db.roll_no == roll_no).first()
    db.delete(data)
    db.commit()
    return data

@app.put("/user/{id}")
def user(roll_no: int, student: Student_schema_fastapi, db: Session=Depends(getdata)):
    data = db.query(Student_db).filter(Student_db.roll_no == roll_no).first()
    data.name = student.name 
    data.city = student.city
    data.marks = student.marks
    db.commit()
    return data

