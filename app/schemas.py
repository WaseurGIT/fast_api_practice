from pydantic import BaseModel, HttpUrl

class CreateFastFoodItem(BaseModel):
    name: str
    price: int
    image: HttpUrl