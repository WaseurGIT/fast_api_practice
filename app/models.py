import uuid
from sqlalchemy import Column, Integer, String, Float, Uuid
from .database import Base

class FastFoodItem(Base):
    __tablename__ = "fast_food_items"
    id = Column(Uuid, primary_key=True, default=uuid.uuid4, index=True)
    name = Column(String, nullable=False)
    price = Column(Integer, nullable=False)
    image = Column(String, nullable=False)