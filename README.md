# Hotel Management System (Tkinter + MySQL)

A complete IBDP-style desktop Hotel Management System built with **Python 3.11+**, **Tkinter / ttk**, and **MySQL**. The application is designed for reception staff and a manager, with secure login, guest/room/reservation management, overlap detection, billing, invoices, and persistent storage.

## Project Structure

```text
hotel-management/
├── auth.py
├── config.py
├── db.py
├── logic.py
├── main.py
├── models.py
├── README.md
├── requirements.txt
├── schema.sql
├── ui_billing.py
├── ui_dashboard.py
├── ui_guests.py
├── ui_login.py
├── ui_reservations.py
├── ui_rooms.py
├── ui_search.py
├── utils.py
└── tests/
    └── test_logic.py
```

## System Design Overview

### User Roles and Authentication
- Users must log in before they can access the management dashboard.
- Passwords are stored securely using **PBKDF2-HMAC-SHA256** with a per-user salt.
- On first launch, the application automatically creates a default manager account:
  - **Username:** `admin`
  - **Password:** `admin123`

> Change the default password immediately after setup in a real deployment.

### Database Schema
The app uses a MySQL database named `hotel_management`. The included `schema.sql` file creates these tables:

- `users`
- `guests`
- `rooms`
- `reservations`
- `services`
- `invoices`

Each table uses primary keys, appropriate data types, foreign keys, and indexes for frequently searched fields.

### Main Algorithms Included
1. **Booking overlap detection**  
   Reservation conflicts are rejected when the selected room already has an active reservation where:

   ```text
   existing.check_in < new_check_out AND existing.check_out > new_check_in
   ```

   This treats bookings as half-open ranges `[check_in, check_out)`, so a guest can check in on the same day another guest checks out.

2. **Billing calculation**  
   The bill is calculated as:

   ```text
   room_rate × nights + services + tax
   ```

   The app displays room charge, services total, subtotal, tax amount, and final total.

3. **Authentication check**  
   Login verifies a username and hashed password using a secure comparison.

4. **Input validation**  
   Forms reject empty fields, bad numbers, invalid dates, and check-out dates that are before or equal to check-in dates.

## SQL Setup

1. Open MySQL.
2. Create the database if it does not already exist:

```sql
CREATE DATABASE IF NOT EXISTS hotel_management;
```

3. Either let the application create the tables automatically on login, or run the included schema manually:

```bash
mysql -u root -p hotel_management < schema.sql
```

## Configuration

Update `config.py` with your own MySQL credentials if needed:

```python
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "password",
    "database": "hotel_management",
    "port": 3306,
}
```

You can also use environment variables instead:

- `HOTEL_DB_HOST`
- `HOTEL_DB_USER`
- `HOTEL_DB_PASSWORD`
- `HOTEL_DB_NAME`
- `HOTEL_DB_PORT`
- `HOTEL_ADMIN_USER`
- `HOTEL_ADMIN_PASSWORD`

## Installation

1. Make sure **Python 3.11+** and **MySQL** are installed.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Running the App

```bash
python main.py
```

## Features Implemented

### 1. Login / Logout
- Secure login page with hashed password verification.
- Logout button on the dashboard.

### 2. Guest Management
- Add guest records.
- Edit selected guest records.
- Search guests by name, phone, or email.
- Display records in a `Treeview`.

### 3. Room Management
- Add room records.
- Update room details.
- Search rooms by room number, type, or status.
- Display rooms in a `Treeview`.

### 4. Reservation Management
- Create reservations.
- Edit reservations.
- Cancel reservations.
- Search reservations.
- Prevent overlapping room bookings.
- Check room availability for a date range.

### 5. Billing and Invoice Generation
- Add service charges to a reservation.
- Preview invoice totals inside the GUI.
- Generate and store invoices in MySQL.
- Display previously generated invoices.

### 6. Search Page
- Search guests, rooms, and reservations from one place.
- Check room availability from the search screen.

## Example Workflow

1. Log in using the manager account.
2. Add guests in the **Guests** tab.
3. Add hotel rooms in the **Rooms** tab.
4. Create a booking in the **Reservations** tab.
5. Add any extra services in the **Billing** tab.
6. Preview and generate an invoice.
7. Use the **Search** tab to find stored records or available rooms.

## Testing

Basic testable logic is included in `tests/test_logic.py` using `unittest`.

Run tests with:

```bash
python -m unittest discover -s tests -v
```

## Notes for IA Documentation

This project is suitable for an IBDP Computer Science IA because it demonstrates:

- modular program design
- GUI-based user interaction
- SQL persistence
- algorithmic thinking for booking conflicts
- validation and error handling
- secure password handling
- real-world business logic (billing, invoices, reservations)

## Troubleshooting

### MySQL connection error
- Make sure MySQL is running.
- Confirm the database exists.
- Check credentials in `config.py`.
- Ensure the `mysql-connector-python` package is installed.

### No login works
- The app seeds the default manager account only after it can connect to the database and create tables.
- If the database already has users, log in with one of those accounts.

## License

This project is provided for educational use.
