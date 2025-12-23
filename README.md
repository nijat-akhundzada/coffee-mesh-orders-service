# CoffeeMesh - Orders Service

A microservice for managing coffee shop orders as part of the CoffeeMesh application.

## Overview

This service provides a RESTful API to handle the complete lifecycle of an order, from placement to payment and cancellation. It is designed with a clean, layered architecture to ensure separation of concerns and maintainability.

## Features

- **Order Management**: Create, read, update, and delete orders.
- **Order Lifecycle**: Pay for orders and cancel them.
- **Filtering**: List orders with filters (e.g., by cancellation status).
- **API Documentation**: Interactive OpenAPI (Swagger UI) documentation.

## Tech Stack & Architecture

- **Framework**: [FastAPI](https://fastapi.tiangolo.com/)
- **Database**: [SQLAlchemy](https://www.sqlalchemy.org/) for ORM and [Alembic](https://alembic.sqlalchemy.org/) for migrations.
- **Data Validation**: [Pydantic](https://docs.pydantic.dev/)
- **Package Management**: [uv](https://github.com/astral-sh/uv)
- **Linting**: [Ruff](https://github.com/astral-sh/ruff)

The project follows a classic 3-layer architecture:

1.  **Web/API Layer**: Handles HTTP requests and responses.
2.  **Service/Business Logic Layer**: Contains the core application logic.
3.  **Repository/Data Access Layer**: Abstracts database interactions.

## Getting Started

### Prerequisites

- Python 3.11+
- `uv` installed (`pip install uv`)

### Installation & Setup

1.  **Clone the repository:**

    ```bash
    git clone [<your-repo-url>](https://github.com/nijat-akhundzada/coffee-mesh-orders-service.git)
    cd orders
    ```

2.  **Install dependencies:**
    This command installs all dependencies defined in `pyproject.toml`, including development dependencies like `pytest`.

    ```bash
    uv sync
    ```

3.  **Set up environment variables:**
    This service communicates with a Kitchen service and a Payments service. Create a `.env` file in the root directory and configure the URLs. The application uses Pydantic's `BaseSettings` to load these variables.

    ```env
    # .env
    KITCHEN_SERVICE_URL="http://localhost:8001/kitchen"
    PAYMENTS_SERVICE_URL="http://localhost:8002/payments"
    ```

4.  **Run database migrations:**
    The application uses Alembic to manage the database schema.

    ```bash
    # To generate a new migration after model changes:
    # alembic revision --autogenerate -m "Your migration message"

    # To apply the latest migrations to the database:
    alembic upgrade head
    ```

    This will create an `orders.db` SQLite file in the root directory.

### Running the Application

To run the development server:

```bash
uvicorn src.web.app:app --reload
```

The application will be available at `http://127.0.0.1:8000`.

### API Documentation

Once the application is running, the interactive API documentation (Swagger UI) is available at:

- [http://127.0.0.1:8000/docs/orders](http://127.0.0.1:8000/docs/orders)

The OpenAPI schema is available at `/openapi/orders.json`.

### Endpoints

- `GET /orders`: List orders.
- `POST /orders`: Create a new order.
- `GET /orders/{order_id}`: Get a specific order.
- `PUT /orders/{order_id}`: Update an order.
- `DELETE /orders/{order_id}`: Delete an order.
- `POST /orders/{order_id}/pay`: Pay for an order.
- `POST /orders/{order_id}/cancel`: Cancel an order.

## Running Tests

To run the test suite:

```bash
pytest
```
