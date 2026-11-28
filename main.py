from fastapi import FastAPI, HTTPException, status, Query
from pydantic import BaseModel, Field, EmailStr


# Meal models
class MealCreate(BaseModel):
    name: str = Field(min_length=2)
    description: str = Field(min_length=1)
    price: float = Field(gt=0)
    category: str
    is_available: bool = True


class MealUpdate(BaseModel):
    name: str = Field(min_length=2)
    description: str = Field(min_length=1)
    price: float = Field(gt=0)
    category: str
    is_available: bool


class MealResponse(MealCreate):
    id: int


# Customer model
class Customer(BaseModel):
    name: str = Field(min_length=1)
    email: EmailStr
    phone: str = Field(min_length=1)


# Delivery Address model
class DeliveryAddress(BaseModel):
    street: str = Field(min_length=1)
    city: str = Field(min_length=1)
    state: str = Field(min_length=1)


# Ordered Meal model
class OrderedMeal(BaseModel):
    meal_id: int
    quantity: int = Field(gt=0)


# Order creation model
class OrderCreate(BaseModel):
    customer: Customer
    delivery_address: DeliveryAddress
    items: list[OrderedMeal] = Field(min_length=1)
    payment_method: str = Field(min_length=1)


# Order update model
class OrderUpdate(BaseModel):
    customer: Customer
    delivery_address: DeliveryAddress
    items: list[OrderedMeal] = Field(min_length=1)
    payment_method: str = Field(min_length=1)
    status: str = "pending"


# Order response model
class OrderResponse(BaseModel):
    order_id: int
    customer: Customer
    delivery_address: DeliveryAddress
    items: list[OrderedMeal]
    total_amount: float
    payment_method: str
    status: str


app = FastAPI(
    title="NaijaChop API",
    description="A REST API for managing meals and customer food orders.",
    version="1.0.0",
)

meals = []
orders = []

meal_id_counter = 1
order_id_counter = 1


@app.get("/")
def read_root():
    return {
        "message": "Welcome to NaijaChop Food Ordering API",
        "status": "running",
    }


@app.get("/health")
def read_health():
    return {
        "status": "healthy",
    }