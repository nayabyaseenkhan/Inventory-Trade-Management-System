# 📦 Nexora Traders — Inventory & Trade Management System

A **Streamlit-based Inventory & Trade Management System** designed for small and medium-sized wholesale businesses to manage products, suppliers, customers, purchases, sales, inventory, billing, invoices, and business reports from a single application.

The system uses **Python, Streamlit, SQLite, Pandas, and ReportLab** to provide a simple business management solution with role-based login and PDF invoice generation.

---

## 🚀 Features

### 🔐 Authentication & Role Management

- Secure login system
- Admin, Manager, and Staff roles
- Role-based navigation and access
- Logout functionality

### 📦 Product Management

- Add and manage products
- Product categories
- Purchase price and selling price
- Current stock quantity
- Minimum stock level
- Stock availability status

### 🏢 Supplier Management

- Add suppliers
- Supplier contact information
- Supplier address
- Supplier records for purchase management

### 👥 Customer Management

- Add customers
- Customer contact information
- Customer address
- Customer records for sales and billing

### 🛒 Purchase Management

- Record new purchases
- Select supplier and product
- Enter purchase price and quantity
- Automatically increase product stock
- Maintain purchase history
- Track purchase value

### 💰 Sales Management

- Record new sales
- Select customer and product
- Validate available stock before selling
- Automatically decrease stock
- Maintain sales history
- Track total sales value

### 📦 Inventory Management

- View current inventory
- Total products
- Total stock units
- Low-stock product count
- Stock movement history
- Track stock-in and stock-out
- Low-stock alerts

### 🧾 Billing & Invoice Management

- Create multi-product invoices
- Select customers
- Add multiple products to an invoice
- Quantity validation against available stock
- Discount support
- Tax calculation
- Automatic grand total calculation
- Invoice numbering
- Invoice history
- Generate invoice PDFs
- Download invoices as PDF files

### 📊 Business Dashboard

Provides an overview of the business including:

- Total sales
- Total purchases
- Inventory value
- Total customers
- Total products
- Low-stock items
- Revenue
- Estimated gross difference
- Low-stock products
- Recent sales
- Recent invoices

### 📈 Reports & Analytics

- Filter reports by date
- Revenue analysis
- Cost of Goods Sold (COGS)
- Gross profit
- Gross profit margin
- Units sold
- Sales trends
- Top-selling products
- Purchase analysis
- Sales details
- Purchase details
- Download sales reports as CSV
- Download purchase reports as CSV

---

# 🛠️ Tech Stack

- **Python**
- **Streamlit**
- **SQLite**
- **Pandas**
- **ReportLab**
- **HTML/CSS**
- **Git & GitHub**

---

# 🏗️ Project Architecture

The application follows a modular structure where database operations, authentication, UI modules, invoice generation, and styling are separated into different files.

```text
Inventory-Trade-Management-System/
│
├── database/
│   ├── database.py
│   └── seed_data.py
│
├── modules/
│   ├── billing.py
│   ├── customers.py
│   ├── dashboard.py
│   ├── inventory.py
│   ├── products.py
│   ├── purchases.py
│   ├── reports.py
│   ├── sales.py
│   └── suppliers.py
│
├── utils/
│   ├── auth.py
│   ├── invoice.py
│   └── style.py
│
├── app.py
├── inventory.db
├── README.md
├── requirements.txt
└── .gitignore

📂 Project Structure Explained
app.py

Main application entry point.

Responsible for:

Initializing the database
Applying custom styling
Handling login
Managing user sessions
Role-based navigation
Loading application modules
database/

Contains the database-related files.

database.py

Creates and initializes the SQLite database.

Main database tables include:

products
customers
suppliers
purchases
sales
stock_movements
invoices
invoice_items
users

It also creates the default application users.

seed_data.py

Used for loading demonstration/sample business data into the system.

modules/

Contains the main business functionality of the application.

products.py

Handles:

Product creation
Product information
Pricing
Stock quantity
Minimum stock
suppliers.py

Handles supplier records and supplier management.

customers.py

Handles customer records and customer management.

purchases.py

Handles:

Purchase recording
Supplier selection
Product selection
Purchase quantity
Purchase price
Stock increase
Purchase history
sales.py

Handles:

Sales recording
Customer selection
Product selection
Stock validation
Stock reduction
Sales history
inventory.py

Handles:

Current inventory
Stock movements
Low-stock monitoring
Inventory summary
billing.py

Handles:

Invoice creation
Multiple invoice items
Discount
Tax
Grand total
Invoice history
Stock reduction
Invoice PDF generation
dashboard.py

Provides the main business overview and KPI dashboard.

reports.py

Provides business reports and analytics with date filtering and CSV export.

utils/

Contains reusable application utilities.

auth.py

Handles:

User authentication
Login
Session management
Role information
invoice.py

Handles PDF invoice generation.

style.py

Contains custom Streamlit/CSS styling used throughout the application.

🗄️ Database Design

The application uses SQLite as its database.

Products

Stores product information and inventory quantities.

product_id
product_name
category
purchase_price
selling_price
stock_quantity
minimum_stock
Customers

Stores customer information.

customer_id
customer_name
phone
address
Suppliers

Stores supplier information.

supplier_id
supplier_name
phone
address
Purchases

Stores purchase transactions.

purchase_id
supplier_id
product_id
quantity
purchase_price
purchase_date
Sales

Stores sales transactions.

sale_id
customer_id
product_id
quantity
selling_price
sale_date
Stock Movements

Tracks changes in inventory.

movement_id
product_id
movement_type
quantity
reference_id
movement_date

Purchase transactions create positive stock movements, while sales create negative stock movements.

Invoices

Stores invoice-level information.

invoice_id
invoice_number
customer_id
invoice_date
subtotal
discount
tax
grand_total
Invoice Items

Stores individual products inside an invoice.

item_id
invoice_id
product_id
quantity
selling_price
total_amount
Users

Stores application login credentials and roles.

user_id
username
password
role
🔄 Inventory Workflow

The application automatically updates inventory when transactions are recorded.

Purchase
New Purchase
      ↓
Purchase Record Created
      ↓
Product Stock Increased
      ↓
Stock Movement Recorded
Sale
New Sale
      ↓
Stock Availability Checked
      ↓
Sale Record Created
      ↓
Product Stock Decreased
      ↓
Stock Movement Recorded
Invoice
Create Invoice
      ↓
Add Products
      ↓
Validate Stock
      ↓
Calculate Subtotal
      ↓
Apply Discount
      ↓
Calculate Tax
      ↓
Calculate Grand Total
      ↓
Create Invoice
      ↓
Record Sales
      ↓
Decrease Stock
      ↓
Record Stock Movement
      ↓
Generate PDF Invoice
🔐 Default Login Credentials

The application includes three default roles.

Admin
Username: admin
Password: admin123
Role: Admin
Manager
Username: manager
Password: manager123
Role: Manager
Staff
Username: staff
Password: staff123
Role: Staff

⚠️ These credentials are intended for demonstration purposes. For production use, passwords should be securely hashed and managed through a proper authentication system.

👤 Role-Based Access
Admin

Admin users have access to:

Dashboard
Products
Suppliers
Customers
Purchases
Sales
Inventory
Billing
Reports
Manager

Manager users have access to:

Dashboard
Products
Customers
Purchases
Sales
Inventory
Billing
Reports
Staff

Staff users have access to:

Dashboard
Customers
Sales
Billing
⚙️ Installation
1. Clone the Repository
git clone https://github.com/YOUR_USERNAME/Inventory-Trade-Management-System.git

Move into the project directory:

cd Inventory-Trade-Management-System
2. Create a Virtual Environment
python -m venv venv
Windows
venv\Scripts\activate
Linux / macOS
source venv/bin/activate
3. Install Dependencies
pip install -r requirements.txt
▶️ Run the Application

Start the Streamlit application using:

streamlit run app.py

The application will open in your browser.

Usually:

http://localhost:8501
📋 Application Flow
Login
  ↓
Role-Based Dashboard
  ↓
Products / Suppliers / Customers
  ↓
Purchases
  ↓
Inventory Updated
  ↓
Sales / Billing
  ↓
Stock Updated
  ↓
Invoices Generated
  ↓
Dashboard & Reports
📊 Business Dashboard

The dashboard provides a quick overview of business performance.

Key metrics include:

Total Sales
Total Purchases
Inventory Value
Customers
Products
Low Stock Items
Revenue
Estimated Gross Difference

It also displays:

Low-stock products
Recent sales
Recent invoices
⚠️ Low Stock Management

Each product has a configurable minimum stock level.

The application compares:

Current Stock
        ↓
Minimum Stock

If:

Current Stock <= Minimum Stock

the product is classified as:

Low Stock

Low-stock products are displayed in the Inventory section and on the Business Dashboard.

📈 Reports

The Reports section allows users to select a date range and analyze:

Revenue
COGS
Gross Profit
Gross Profit Margin
Units Sold
Purchase Value
Sales Trends
Top-Selling Products
Supplier Purchase Analysis

Reports can also be exported as CSV files.

🧾 Invoice PDF

The Billing module allows users to generate professional PDF invoices.

Invoice information includes:

Invoice number
Invoice date
Customer
Products
Quantity
Selling price
Item total
Subtotal
Discount
Tax
Grand total

Generated invoices can be downloaded directly from the application.

💡 Key Functional Concepts Demonstrated

This project demonstrates practical implementation of:

Python application development
Streamlit UI development
SQLite database management
CRUD operations
SQL joins
Database relationships
Transaction processing
Inventory management
Stock validation
Role-based access
Session state management
Data visualization
Business KPI calculation
Report generation
CSV export
PDF generation
Modular Python architecture
🔗 Database Relationships

The application uses relational database relationships between business entities.

Suppliers
    │
    └── Purchases
            │
            └── Products
                    │
                    ├── Sales
                    │
                    ├── Invoice Items
                    │
                    └── Stock Movements

Customers
    │
    ├── Sales
    │
    └── Invoices
            │
            └── Invoice Items
🧪 Demo Data

The project contains:

database/seed_data.py

which can be used to populate the application with sample business data for demonstration and testing.

🔒 Security Note

This project is intended as a portfolio/demo application.

For a production deployment, additional security improvements should be implemented, including:

Password hashing
Secure authentication
Environment variables for sensitive configuration
Database backup strategy
User permission management
Input validation
Production-grade database configuration
🚀 Future Enhancements

Possible future improvements include:

Advanced user permission management
Password hashing
Supplier purchase analytics
Customer purchase history
Multiple products in sales transactions
Inventory valuation methods
Automated low-stock notifications
Excel report export
Advanced charts
Monthly and yearly financial reports
Cloud database integration
Production authentication
Online deployment
📸 Application Modules

The application contains the following major modules:

🔐 Login & Authentication
📊 Business Dashboard
📦 Product Management
🏢 Supplier Management
👥 Customer Management
🛒 Purchase Management
💰 Sales Management
📦 Inventory Management
🧾 Billing & Invoices
📈 Reports & Analytics
🎯 Project Objective

The main objective of Nexora Traders — Inventory & Trade Management System is to provide a centralized digital solution for managing day-to-day wholesale business operations.

Instead of maintaining separate records for products, suppliers, customers, purchases, sales, inventory, and invoices, the system connects these processes through a single SQLite-backed application.

👨‍💻 Author

Nayab Yaseen Khan

B.Tech — Artificial Intelligence & Data Science

⭐ Project Highlights

A complete business-oriented Streamlit application demonstrating how Python, SQL, data processing, and modular application design can be combined to build a practical Inventory & Trade Management System.


### After pasting

Your final VS Code structure should remain:

```text
Inventory-Trade-Management-System/
│
├── database/
│   ├── database.py
│   └── seed_data.py
│
├── modules/
│   ├── billing.py
│   ├── customers.py
│   ├── dashboard.py
│   ├── inventory.py
│   ├── products.py
│   ├── purchases.py
│   ├── reports.py
│   ├── sales.py
│   └── suppliers.py
│
├── utils/
│   ├── auth.py
│   ├── invoice.py
│   └── style.py
│
├── app.py
├── inventory.db
├── README.md
├── requirements.txt
└── .gitignore