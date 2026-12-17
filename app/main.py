import os
from dotenv import load_dotenv
from uuid import UUID
from fastapi import FastAPI, Depends
from pydantic import BaseModel, HttpUrl
import psycopg2
from psycopg2.extras import RealDictCursor
import time
from fastapi.middleware.cors import CORSMiddleware

from . import models, schemas
from sqlalchemy.orm import Session
from .database import engine, get_db
from .schemas import CreateFastFoodItem

load_dotenv()  # Load environment variables from .env file

app = FastAPI()

# it creates the model
models.Base.metadata.create_all(bind=engine)


origins = ["http://localhost:5173"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# define request body schema
# users = []


# class User(BaseModel):
#     name: str
#     age: int
#     email: str
#     phone: str
#     education: str
#     message: str
#     address: str
#     website: HttpUrl


# connection to postgres database

DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

while True:
    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            port=DB_PORT,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD,
            cursor_factory=RealDictCursor,
        )
        cursor = conn.cursor()
        print("Database connection was successful!")
        break
    except Exception as error:
        print("Error connecting to database:", error)
        time.sleep(2)


@app.get("/bar_items")
def get_bar_items():
    cursor.execute("SELECT * FROM bar_items")
    result = cursor.fetchall()
    return {"success": True, "data": result}


# post method to create a new bar item
class bar_item(BaseModel):
    name: str
    price: int
    image: HttpUrl


@app.post("/bar_items")
def create_bar_item(item: bar_item):
    cursor.execute(
        """INSERT INTO bar_items (name, price, image) VALUES (%s, %s, %s) RETURNING *""",
        (item.name, item.price, str(item.image)),
    )
    conn.commit()
    new_item = cursor.fetchall()
    return {"bar_item": new_item}


# post method to create a new fast food item, using SQLAlchemy ORM
@app.post("/fast_food_items")
def create_fast_food_item(item: CreateFastFoodItem, db: Session = Depends(get_db)):
    new_fast_food_item = models.FastFoodItem(
        name=item.name, price=item.price, image=str(item.image)
    )
    db.add(new_fast_food_item)
    db.commit()
    db.refresh(new_fast_food_item)
    return {
        "success": True,
        "data": {
            "id": new_fast_food_item.id,
            "name": new_fast_food_item.name,
            "price": new_fast_food_item.price,
            "image": new_fast_food_item.image,
        },
    }


@app.delete("/bar_items/{id}")
def delete_bar_item(id: UUID):
    cursor.execute("""DELETE FROM bar_items WHERE id = %s RETURNING *""", (str(id),))
    deleted_item = cursor.fetchone()
    conn.commit()
    if deleted_item:
        return {"success": True, "deleted_item": deleted_item}
    else:
        return {"success": False, "message": "Item not found"}


@app.patch("/bar_items/{id}")
def update_bar_item(id: UUID, item: bar_item):
    cursor.execute(
        """UPDATE bar_items SET name = %s, price = %s, image = %s WHERE id = %s RETURNING *""",
        (str(item.name), item.price, str(item.image), str(id)),
    )
    updated_item = cursor.fetchone()
    conn.commit()
    if updated_item:
        return {"success": True, "updated_item": updated_item}
    else:
        return {"success": False, "message": "Item not found"}


@app.get("/fast_food_items")
def get_fast_food_items(db: Session = Depends(get_db)):
    fast_food_items = db.query(models.FastFoodItem).all()
    return {"success": True, "data": fast_food_items}


@app.get("/fast_food_items/{id}")
def get_fast_food_item(id: UUID, db: Session = Depends(get_db)):
    fast_food_item = (
        db.query(models.FastFoodItem).filter(models.FastFoodItem.id == id).first()
    )
    if fast_food_item:
        return {"success": True, "data": fast_food_item}
    else:
        return {"success": False, "message": "Item not found"}
    
@app.patch("/fast_food_items/{id}")
def update_fast_food_item(id: UUID, item: CreateFastFoodItem, db: Session = Depends(get_db)):
    fast_food_item = (
        db.query(models.FastFoodItem).filter(models.FastFoodItem.id == id).first()
    )
    if fast_food_item:
        fast_food_item.name = item.name
        fast_food_item.price = item.price
        fast_food_item.image = str(item.image)
        db.commit()
        db.refresh(fast_food_item)
        return {"success": True, "updated_item": fast_food_item}
    else:
        return {"success": False, "message": "Item not found"}

@app.delete("/fast_food_items/{id}")
def delete_fast_food_item(id: UUID, db: Session = Depends(get_db)):
    fast_food_item = (
        db.query(models.FastFoodItem).filter(models.FastFoodItem.id == id).first()
    )
    if fast_food_item:
        db.delete(fast_food_item)
        db.commit()
        return {"success": True, "deleted_item": fast_food_item}
    else:
        return {"success": False, "message": "Item not found"}