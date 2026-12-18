
from fastapi import FastAPI,HTTPException
import psycopg2
from pydantic import BaseModel

app = FastAPI()

connection = psycopg2.connect(
    host="localhost",
    port="5432",
    database="postgres",
    user="postgres",
    password="2505"
)

class Student(BaseModel):
    id: int
    name: str
    course: str

@app.get("/students")
def get_all_students():
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM students")
    rows = cursor.fetchall()
    result=[]
    for row in rows:
        result.append({
            'id':row[0],
            'name':row[1],
            'course':row[2]
        })
    cursor.close()    
    return result
#Get single student
@app.get('/students/{id}')
def get_single_student(id : int):
    try:
        cursor=connection.cursor()
        cursor.execute('SELECT * FROM students WHERE id=%s',(id,))
        row = cursor.fetchone()
        cursor.close()
        return{
                'id':row[0],
                'name':row[1],
                'course':row[2]
        }
    except:
        raise HTTPException(status_code=404,detail='ID not found')#error 404 when data not found in db

# Creat Studen Record
@app.post('/students')
def creat_student_record(student: Student):
    try:
        cursor=connection.cursor()
        cursor.execute('INSERT INTO students VALUES (%s,%s,%s)',(student.id,student.name,student.course))
        connection.commit()
        return HTTPException(status_code=200,detail='Student Recors Successfully Created!!!')

    except psycopg2.IntegrityError:
        connection.rollback()
        return HTTPException(status_code=400,detail="ID Already exist")

#update Students Record
@app.put('/students/{id}')
def update_student_record(id: int, student: Student):
    try:
        cursor = connection.cursor()

        cursor.execute(
            'UPDATE students SET name=%s, course=%s WHERE id=%s',
            (student.name, student.course, id)
        )

        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail='ID Not Found')

        connection.commit()
        cursor.close()

        raise HTTPException(status_code=200, detail='Record Updated Successfully')

    except psycopg2.IntegrityError:
        raise HTTPException(status_code=400,detail='New ID already')