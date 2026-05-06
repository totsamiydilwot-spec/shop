# MERIDIAN ERP & E-Commerce Platform ✦

A comprehensive, high-performance end-to-end e-commerce, CRM, and ERP system tailored for luxury brands. Built with a minimalist and premium UI/UX design, MERIDIAN serves both as a customer-facing digital boutique and a powerful backend financial intelligence hub.

## 🌟 Key Capabilities

### 1. Advanced ERP & Financial Intelligence
* **Real-time Finance Dashboard:** Automatically calculates Invested Capital, Expected Markup, Gross Profit, and Net Profit.
* **Loss & Expense Tracking:** Tracks exact operational expenses (marketing, rent, salaries), warehouse damages, and refunded orders with detailed historical logs.
* **Payment Management:** Split payments, fractional payments, and remaining balance tracking on individual orders.

### 2. Premium Customer Storefront
* **Luxury Dark Mode UI:** Glassmorphism, soft shadows, modern typography, and smooth micro-animations.
* **Dynamic Search & Filtering:** High-speed catalog browsing.
* **Customer Loyalty Program:** Automated VIP tiers (Bronze, Silver, Gold) based on Lifetime Value (LTV).

### 3. Order Management & Fulfillment
* **Visual Order Pipeline:** Interactive Kanban-style order status tracking (Pending → Confirmed → Processing → Shipped → Delivered).
* **Automated POS Invoicing:** Generates printable A4 luxury invoices dynamically equipped with auto-generated QR codes pointing to specific order URLs.
* **Credit (Nasiya) System:** Tracks layaway/credit orders with specific due dates, auto-flagging overdue payments.

### 4. Technical Architecture
* **Full Dockerization:** Ships with `docker-compose` configured for PostgreSQL and Gunicorn, enabling 1-click deployments.
* **Database Optimization:** Uses Django `aggregate()`, `F()`, `ExpressionWrapper`, and `Coalesce` for sub-millisecond complex financial query performance.

## 🛠 Tech Stack

* **Backend:** Python 3.12, Django 6.0
* **Database:** PostgreSQL 16 (Production) / SQLite (Local Dev)
* **Frontend:** Django Templates, Vanilla CSS, Vanilla JS
* **Infrastructure:** Docker, Docker Compose, Gunicorn

---

## 🚀 Quick Start Guide

Prerequisites: [Docker](https://www.docker.com/) and **Docker Compose** installed.

### 1. Clone the Repository

```bash
git clone https://github.com/totsamiydilwot-spec/shop.git
cd shop
```

### 2. Build and Run Containers

```bash
docker-compose up -d --build
```
This automatically installs dependencies, applies migrations, and starts the server on port `8000`.

### 3. Accessing the Platform

* **Customer Storefront:** `http://localhost:8000/`
* **Management Dashboard (ERP):** `http://localhost:8000/manager/`

*Note: Access to the Management Dashboard requires a staff or admin account.*

## 📁 Project Structure
```text
shop/
├── apps/               # Modular Django apps (accounts, catalog, manager, orders, returns, warehouse)
├── core/               # App configuration and settings
├── ecommerce/          # Root project folder (settings, urls)
├── media/              # User-uploaded content (images, profiles)
├── static/             # Static assets (CSS, JS, Fonts)
├── templates/          # HTML Templates (manager & storefront)
├── Dockerfile          # Image configuration
└── docker-compose.yml  # Container orchestration
```

## 👨‍💻 Maintainers
* **tot.samiy** - Lead Developer & Architect
