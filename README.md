# NaijaChop API

A REST API for managing meals and customer food orders, built with **FastAPI** and **Pydantic**. The API supports meal management, customer orders, order status updates, cancellations, filtering, and automatic order total calculation.

## Features

- **Meal Management:** Create, retrieve, update, and delete meals.
- **Meal Filtering:** Filter meals by category, availability, and name search.
- **Order Management:** Create, retrieve, update, and cancel customer orders.
- **Order Filtering:** Filter orders by status and customer email.
- **Automatic Price Calculation:** Calculate order totals based on meal prices and quantities.
- **Data Validation:** Validate request payloads using Pydantic models.
- **Availability Checks:** Prevent customers from ordering unavailable or nonexistent meals.
- **In-Memory Storage:** Store meals and orders using Python data structures without a database.

## Technologies Used

- Python
- FastAPI
- Pydantic
- Uvicorn

## Project Structure

```text
NaijaChop-API/
├── main.py
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/biyiemmy/naijachop-api.git
```

Navigate into the project directory:

```bash
cd naijachop-api
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
```

### 3. Activate the virtual environment

**macOS/Linux:**

```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the API

```bash
uvicorn main:app --reload
```

The API will be available at:

- **API Base URL:** http://127.0.0.1:8000
- **Swagger UI:** http://127.0.0.1:8000/docs
- **ReDoc:** http://127.0.0.1:8000/redoc

## API Endpoints

### General

| Method | Endpoint  | Description                    |
| ------ | --------- | ------------------------------ |
| GET    | `/`       | Welcome message and API status |
| GET    | `/health` | Check API health               |

### Meals

| Method | Endpoint           | Description                              |
| ------ | ------------------ | ---------------------------------------- |
| GET    | `/meals`           | Retrieve all meals with optional filters |
| GET    | `/meals/{meal_id}` | Retrieve a meal by ID                    |
| POST   | `/meals`           | Create a new meal                        |
| PUT    | `/meals/{meal_id}` | Update an existing meal                  |
| DELETE | `/meals/{meal_id}` | Delete a meal                            |

### Orders

| Method | Endpoint             | Description                               |
| ------ | -------------------- | ----------------------------------------- |
| POST   | `/orders`            | Create a new customer order               |
| GET    | `/orders`            | Retrieve all orders with optional filters |
| GET    | `/orders/{order_id}` | Retrieve an order by ID                   |
| PUT    | `/orders/{order_id}` | Update an existing order                  |
| DELETE | `/orders/{order_id}` | Cancel an order                           |

## Filtering and Search

### Meals

The `GET /meals` endpoint supports the following query parameters:

| Parameter      | Description              | Example              |
| -------------- | ------------------------ | -------------------- |
| `category`     | Filter meals by category | `?category=local`    |
| `is_available` | Filter by availability   | `?is_available=true` |
| `search`       | Search meal names        | `?search=rice`       |

Example:

```http
GET /meals?category=local&is_available=true
```

### Orders

The `GET /orders` endpoint supports filtering by order status and customer email.

| Parameter        | Description                     | Example                            |
| ---------------- | ------------------------------- | ---------------------------------- |
| `status`         | Filter orders by status         | `?status=pending`                  |
| `customer_email` | Filter orders by customer email | `?customer_email=john@example.com` |

Example:

```http
GET /orders?status=pending&customer_email=john@example.com
```

## Data Models

### Meal

| Field          | Type    | Description            |
| -------------- | ------- | ---------------------- |
| `id`           | Integer | Unique meal identifier |
| `name`         | String  | Meal name              |
| `description`  | String  | Meal description       |
| `price`        | Float   | Meal price             |
| `category`     | String  | Meal category          |
| `is_available` | Boolean | Availability status    |

### Customer

| Field   | Type   | Description              |
| ------- | ------ | ------------------------ |
| `name`  | String | Customer's name          |
| `email` | Email  | Customer's email address |
| `phone` | String | Customer's phone number  |

### Delivery Address

| Field    | Type   | Description    |
| -------- | ------ | -------------- |
| `street` | String | Street address |
| `city`   | String | City           |
| `state`  | String | State          |

### Ordered Meal

| Field      | Type    | Description             |
| ---------- | ------- | ----------------------- |
| `meal_id`  | Integer | ID of the selected meal |
| `quantity` | Integer | Number of units ordered |

### Order

| Field              | Type    | Description                          |
| ------------------ | ------- | ------------------------------------ |
| `order_id`         | Integer | Unique order identifier              |
| `customer`         | Object  | Customer information                 |
| `delivery_address` | Object  | Delivery address                     |
| `items`            | Array   | Meals and quantities ordered         |
| `total_amount`     | Float   | Automatically calculated order total |
| `payment_method`   | String  | Payment method                       |
| `status`           | String  | Order status                         |

## Example Requests

### Create a Meal

**POST `/meals`**

```json
{
  "name": "Ofada Rice",
  "description": "Ofada rice served with traditional ayamase sauce",
  "price": 7000,
  "category": "local",
  "is_available": true
}
```

### Create an Order

**POST `/orders`**

```json
{
  "customer": {
    "name": "John Doe",
    "email": "john@example.com",
    "phone": "08012345678"
  },
  "delivery_address": {
    "street": "12 Allen Avenue",
    "city": "Ikeja",
    "state": "Lagos"
  },
  "items": [
    {
      "meal_id": 1,
      "quantity": 2
    },
    {
      "meal_id": 2,
      "quantity": 1
    }
  ],
  "payment_method": "transfer"
}
```

The API validates the meals in the order, checks their availability, calculates the total amount, and assigns the order a unique ID and default status of `pending`.

### Update an Order

**PUT `/orders/{order_id}`**

An existing order can be updated with customer information, delivery address, ordered meals, payment method, and status.

### Cancel an Order

**DELETE `/orders/{order_id}`**

Cancelling an order changes its status to `cancelled` rather than physically deleting the order.

## Validation and Error Handling

The API uses Pydantic to validate incoming request data.

- Meal names must contain at least two characters.
- Meal descriptions cannot be empty.
- Meal prices must be greater than zero.
- Customer email addresses must be valid email addresses.
- Customer information and delivery address fields must be provided.
- Order quantities must be greater than zero.
- Orders must contain at least one meal.
- Meals must exist and be available before they can be ordered.

Common HTTP responses include:

| Status Code                | Description                   |
| -------------------------- | ----------------------------- |
| `200 OK`                   | Request successful            |
| `201 Created`              | Resource successfully created |
| `204 No Content`           | Resource successfully deleted |
| `404 Not Found`            | Meal or order does not exist  |
| `422 Unprocessable Entity` | Request validation failed     |

## Interactive API Documentation

FastAPI automatically generates interactive API documentation.

- [Swagger UI](http://127.0.0.1:8000/docs)
- [ReDoc](http://127.0.0.1:8000/redoc)

Swagger UI can be used to execute requests, provide request bodies, test query parameters, and inspect responses directly from the browser.

## Storage

This project uses in-memory Python data structures to store meals and orders. It does not use a database.

As a result, newly created meals and orders are not persisted. Data created during runtime is lost when the application restarts, while the predefined meals are loaded again.

## Author

**Emmanuel Adebiyi**

GitHub: [@biyiemmy](https://github.com/biyiemmy)
