# StockSmart - Smart Inventory & Billing Management System

StockSmart is a full-stack inventory and billing management
application designed to help small businesses manage products,
track stock, generate invoices, and analyze sales performance.

## Features

- Secure Admin Login with JWT Authentication
- Password Hashing using Argon2
- Product CRUD Operations
- Product Search and Filtering
- Real-Time Inventory Management
- Automatic Stock Deduction
- Low Stock Alerts
- Multi-Product Billing System
- Automatic Gross Profit Calculation
- PDF Invoice Generation
- Sales History and Transaction Management
- Daily and Monthly Sales Analytics
- Best-Selling Product Analysis
- Category-Wise Inventory Analysis
- Payment Method Analytics
- Responsive Dashboard

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | HTML5, CSS3, JavaScript |
| Backend | Python, FastAPI |
| Database | MySQL |
| ORM | SQLAlchemy |
| Validation | Pydantic |
| Authentication | JWT, Argon2 |
| Visualization | Chart.js |
| PDF Generation | ReportLab |
| API Documentation | Swagger UI |
| Version Control | Git & GitHub |

## System Architecture

Frontend (HTML, CSS, JavaScript)
        |
        | REST API / JSON
        |
FastAPI Backend
        |
Authentication & Business Logic
        |
SQLAlchemy ORM
        |
MySQL Database

## Database Tables

- users
- products
- sales
- sale_items

## Project Structure

    StockSmart/
    ├── backend/
    │   ├── models/
    │   ├── routers/
    │   ├── schemas/
    │   ├── services/
    │   ├── database.py
    │   ├── security.py
    │   └── main.py
    ├── frontend/
    │   ├── css/
    │   ├── js/
    │   └── index.html
    ├── screenshots/
    ├── invoices/
    ├── create_admin.py
    ├── requirements.txt
    ├── .env.example
    ├── .gitignore
    └── README.md

## Installation

### 1. Create a virtual environment

    python -m venv venv

### 2. Activate the environment (Windows)

    .\venv\Scripts\Activate.ps1

### 3. Install dependencies

    pip install -r requirements.txt

### 4. Create MySQL database

    CREATE DATABASE stocksmart;

### 5. Configure environment variables

Copy .env.example to .env and configure your MySQL credentials.

Generate a secure JWT secret:

    python -c "import secrets; print(secrets.token_hex(32))"

Add the generated secret to your .env file.

### 6. Create admin account

    python create_admin.py

### 7. Run the application

    python -m uvicorn backend.main:app --reload

## Application URLs

- Application: http://127.0.0.1:8000
- API Documentation: http://127.0.0.1:8000/docs
- Health Check: http://127.0.0.1:8000/api/health

## Screenshots

### Login Page
![Login](screenshots/login.png)

### Dashboard
![Dashboard](screenshots/dashboard.png)

### Product Management
![Products](screenshots/products.png)

### Billing System
![Billing](screenshots/billing.png)

### Sales History
![Sales](screenshots/sales.png)

### Low Stock Alerts
![Low Stock](screenshots/lowstock.png)

## Security Features

- Argon2 password hashing
- JWT-based authentication
- Protected REST API endpoints
- Role-based admin authorization
- Environment variable configuration
- Server-side input validation
- Database transaction rollback
- Stock validation and row locking

## Future Enhancements

- Barcode Scanner Integration
- GST and Discount Management
- Supplier Management
- Excel Report Export
- Multiple User Roles
- Online Payment Gateway Integration
- Cloud Deployment

## Author

Vikas Tyagi

B.Tech - Computer Science and Engineering

## Project Purpose

This project demonstrates full-stack development,
REST API design, relational database management,
authentication, business logic, and data visualization.