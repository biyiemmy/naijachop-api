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

meals = [
    {
        "id": 1,
        "name": "Jollof Rice",
        "description": "Smoky Nigerian jollof rice served with spicy sauce",
        "price": 5000,
        "category": "local",
        "is_available": True,
    },
    {
        "id": 2,
        "name": "Fried Rice",
        "description": "Nigerian fried rice with mixed vegetables",
        "price": 5500,
        "category": "local",
        "is_available": True,
    },
    {
        "id": 3,
        "name": "Chicken Burger",
        "description": "Grilled chicken burger with lettuce and cheese",
        "price": 7500,
        "category": "continental",
        "is_available": True,
    },
    {
        "id": 4,
        "name": "Meat Pie",
        "description": "Freshly baked Nigerian meat pie",
        "price": 1500,
        "category": "snacks",
        "is_available": False,
    },
    {
        "id": 5,
        "name": "Pounded Yam and Egusi",
        "description": "Traditional pounded yam served with rich egusi soup",
        "price": 6500,
        "category": "local",
        "is_available": True,
    },
]

orders = []

meal_id_counter = 6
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


@app.get("/meals", response_model=list[MealResponse])
def get_meals(
    category: str | None = None,
    is_available: bool | None = None,
    search: str | None = None,
):
    filtered_meals = meals

    if category:
        filtered_meals = [
            meal for meal in filtered_meals
            if meal["category"].lower() == category.lower()
        ]

    if is_available is not None:
        filtered_meals = [
            meal for meal in filtered_meals
            if meal["is_available"] == is_available
        ]

    if search:
        filtered_meals = [
            meal for meal in filtered_meals
            if search.lower() in meal["name"].lower()
        ]

    return filtered_meals


@app.get("/meals/{meal_id}", response_model=MealResponse)
def get_meal(meal_id: int):
    for meal in meals:
        if meal["id"] == meal_id:
            return meal

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Meal with ID {meal_id} not found",
    )


@app.post("/meals",
    response_model=MealResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_meal(meal: MealCreate):
    global meal_id_counter

    new_meal = {
        "id": meal_id_counter,
        **meal.model_dump(),
    }

    meals.append(new_meal)
    meal_id_counter += 1

    return new_meal



@app.put("/meals/{meal_id}", response_model=MealResponse)
def update_meal(meal_id: int, updated_meal: MealUpdate):
    for meal in meals:
        if meal["id"] == meal_id:
            meal.update(updated_meal.model_dump())
            return meal

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Meal with ID {meal_id} not found",
    )


@app.delete(
    "/meals/{meal_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_meal(meal_id: int):
    for index, meal in enumerate(meals):
        if meal["id"] == meal_id:
            meals.pop(index)
            return

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Meal with ID {meal_id} not found",
    )



@app.post(
    "/orders",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_order(order: OrderCreate):
    global order_id_counter

    total_amount = 0

    for item in order.items:
        meal = None

        for available_meal in meals:
            if available_meal["id"] == item.meal_id:
                meal = available_meal
                break

        if meal is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Meal with ID {item.meal_id} not found",
            )

        if not meal["is_available"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Meal '{meal['name']}' is currently unavailable",
            )

        total_amount += meal["price"] * item.quantity

    new_order = {
        "order_id": order_id_counter,
        **order.model_dump(),
        "total_amount": total_amount,
        "status": "pending",
    }

    orders.append(new_order)
    order_id_counter += 1

    return new_order



@app.get("/orders", response_model=list[OrderResponse])
def get_orders(
    status: str | None = Query(default=None),
    customer_email: EmailStr | None = Query(default=None),
):
    filtered_orders = orders

    if status:
        filtered_orders = [
            order for order in filtered_orders
            if order["status"].lower() == status.lower()
        ]

    if customer_email:
        filtered_orders = [
            order for order in filtered_orders
            if order["customer"]["email"].lower() == customer_email.lower()
        ]

    return filtered_orders



@app.get("/orders/{order_id}", response_model=OrderResponse)
def get_order(order_id: int):
    for order in orders:
        if order["order_id"] == order_id:
            return order

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Order with ID {order_id} not found",
    )


@app.put("/orders/{order_id}", response_model=OrderResponse)
def update_order(order_id: int, updated_order: OrderUpdate):
    for order in orders:
        if order["order_id"] == order_id:

            total_amount = 0

            for item in updated_order.items:
                meal = None

                for available_meal in meals:
                    if available_meal["id"] == item.meal_id:
                        meal = available_meal
                        break

                if meal is None:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail=f"Meal with ID {item.meal_id} not found",
                    )

                if not meal["is_available"]:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Meal '{meal['name']}' is currently unavailable",
                    )

                total_amount += meal["price"] * item.quantity

            order.update(updated_order.model_dump(exclude={"status"}))
            order["total_amount"] = total_amount

            return order

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Order with ID {order_id} not found",
    )



@app.delete("/orders/{order_id}", response_model=OrderResponse)
def cancel_order(order_id: int):
    for order in orders:
        if order["order_id"] == order_id:
            order["status"] = "cancelled"
            return order

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Order with ID {order_id} not found",
    )
