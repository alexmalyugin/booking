# Restaurant Table Reservation System

A local restaurant table reservation application built with Python and PostgreSQL.

## Project Structure

```
bookings/
├── entities/              # Entity classes (User, Table, Booking)
│   ├── __init__.py
│   ├── user.py
│   ├── table.py
│   └── booking.py
├── postgres_driver.py    # Database driver
├── backend.py            # Business logic
├── ui_app.py             # Tkinter GUI application
├── config.py             # Configuration management
├── schema.sql            # Database schema
├── .env.example          # Environment variables template
├── requirements.txt      # Python dependencies
└── README.md            # This file
```

## Prerequisites

- Python 3.7 or higher
- PostgreSQL database server (version 12 or higher recommended)
- pgAdmin (optional, for database management)

## Setup Instructions

### 1. Create Virtual Environment

**Windows:**
```powershell
python -m venv venv
```

**Linux/macOS:**
```bash
python3 -m venv venv
```

### 2. Activate Virtual Environment

**Windows PowerShell:**
```powershell
.\venv\Scripts\Activate.ps1
```

**Windows Command Prompt:**
```cmd
venv\Scripts\activate.bat
```

**Linux/macOS:**
```bash
source venv/bin/activate
```

### 3. Install Dependencies

Once the virtual environment is activated, install the required packages:

```bash
pip install psycopg2-binary
```

Or install from requirements.txt:
```bash
pip install -r requirements.txt
```

### 4. Create PostgreSQL Database

#### Using pgAdmin:

1. **Open pgAdmin** and connect to your PostgreSQL server
2. **Right-click on "Databases"** → **Create** → **Database...**
3. **Enter database name:** `booking`
4. **Set owner** (optional): Select your PostgreSQL user (usually `booking_manager`)
5. **Click "Save"**

#### Using psql Command Line:

```sql
CREATE DATABASE booking;
```

### 5. Initialize Database Schema

#### Using pgAdmin:

1. **Right-click on the `booking` database** → **Query Tool**
2. **Click "Open File"** (or press Ctrl+O)
3. **Navigate to and select** `schema.sql` from the project directory
4. **Click "Execute"** (or press F5)
5. **Verify success** - You should see messages confirming:
   - Extension `btree_gist` created
   - Tables created (users, restaurant_tables, bookings)
   - Indexes created
   - Seed data inserted

#### Using psql Command Line:

**As superuser (postgres):**
```bash
# Create schema
psql -U postgres -d booking -f schema.sql

# Make booking_manager the owner of the database (recommended)
# Then connect as postgres and run:
# ALTER DATABASE booking OWNER TO booking_manager;
```

**Or if booking_manager is the owner:**
```bash
psql -U booking_manager -d booking -f schema.sql
```

### 6. Configure Environment Variables

The application automatically loads environment variables from a `.env` file (if present) or from system environment variables. System environment variables take precedence over `.env` file values.

**Option 1: Using .env file (Recommended for development)**

1. **Copy `.env.example` to `.env`:**
   ```bash
   cp .env.example .env
   ```

2. **Edit `.env`** and set your database credentials:
   ```
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=booking
   DB_USER=booking_manager
   DB_PASSWORD=your_password_here
   ```

3. **The application will automatically load values from `.env`** when you run it.

**Option 2: Using System Environment Variables**

**Windows PowerShell:**
```powershell
$env:DB_HOST="localhost"
$env:DB_PORT="5432"
$env:DB_NAME="booking"
$env:DB_USER="booking_manager"
$env:DB_PASSWORD="your_password_here"
```

**Windows Command Prompt:**
```cmd
set DB_HOST=localhost
set DB_PORT=5432
set DB_NAME=booking
set DB_USER=booking_manager
set DB_PASSWORD=your_password_here
```

**Linux/macOS:**
```bash
export DB_HOST=localhost
export DB_PORT=5432
export DB_NAME=booking
export DB_USER=booking_manager
export DB_PASSWORD=your_password_here
```

**Note:** 
- If using `.env` file, values are loaded automatically - no need to set system environment variables.
- If using system environment variables, they must be set in the same terminal session where you run the application.
- System environment variables take precedence over `.env` file values.
- See `.env.example` for reference format.

**To make environment variables persistent:**

**Windows (PowerShell):**
```powershell
[System.Environment]::SetEnvironmentVariable("DB_HOST", "localhost", "User")
[System.Environment]::SetEnvironmentVariable("DB_PORT", "5432", "User")
[System.Environment]::SetEnvironmentVariable("DB_NAME", "booking", "User")
[System.Environment]::SetEnvironmentVariable("DB_USER", "booking_manager", "User")
[System.Environment]::SetEnvironmentVariable("DB_PASSWORD", "your_password", "User")
```

**Linux/macOS (add to ~/.bashrc or ~/.zshrc):**
```bash
export DB_HOST=localhost
export DB_PORT=5432
export DB_NAME=booking
export DB_USER=booking_manager
export DB_PASSWORD=your_password_here
```

## Running the Application

1. **Ensure virtual environment is activated**
2. **Set environment variables** (see step 6 above)
3. **Run the GUI application:**

```bash
python ui_app.py
```

The application will open a Tkinter window with three tabs:
- **Users**: Manage users (add, delete)
- **Tables**: Manage restaurant tables (add, toggle active status)
- **Bookings**: Create bookings, view existing bookings, cancel bookings

## Features

- User management (create, list, delete)
- Table management (create, list, toggle active status)
- Booking creation with availability checking
- Booking filtering (Today, Next 7 days, All)
- Double-booking prevention (application and database level)
- Simple Tkinter GUI

## Troubleshooting

### Common psycopg2 Connection Errors

#### 1. `ModuleNotFoundError: No module named 'psycopg2'`

**Solution:**
- Ensure virtual environment is activated
- Install psycopg2-binary: `pip install psycopg2-binary`

#### 2. `psycopg2.OperationalError: could not connect to server`

**Possible causes and solutions:**

**a) PostgreSQL server is not running:**
- **Windows:** Check Services → PostgreSQL service should be running
- **Linux:** `sudo systemctl status postgresql` or `sudo service postgresql status`
- **macOS:** Check PostgreSQL is running in Activity Monitor

**b) Wrong host/port:**
- Verify `DB_HOST` and `DB_PORT` environment variables
- Default PostgreSQL port is `5432`
- For local connections, use `localhost` or `127.0.0.1`

**c) Connection refused:**
- Check PostgreSQL is listening on the correct port: `netstat -an | grep 5432` (Linux/macOS)
- Verify firewall settings allow connections to PostgreSQL port

#### 3. `psycopg2.OperationalError: FATAL: password authentication failed`

**Solution:**
- Verify `DB_USER` and `DB_PASSWORD` environment variables are correct
- Check PostgreSQL user exists: `psql -U postgres -c "\du"`
- Reset password if needed: `ALTER USER postgres WITH PASSWORD 'new_password';`

#### 4. `psycopg2.OperationalError: FATAL: database "booking" does not exist`

**Solution:**
- Create the database (see step 4 above)
- Verify `DB_NAME` environment variable matches the database name

#### 5. `psycopg2.ProgrammingError: relation "users" does not exist`

**Solution:**
- Run `schema.sql` to create tables (see step 5 above)
- Verify you're connected to the correct database

#### 6. `psycopg2.ProgrammingError: permission denied for table users` or `permission denied for relation users`

**IMPORTANT: If you're getting permission denied errors, follow these steps:**

**QUICK FIX - Make booking_manager the owner:**

1. **Open pgAdmin**
2. **Connect as `postgres` superuser** (very important - must be postgres, not booking_manager)
3. **Expand Servers** → Your server → **Databases** → **booking**
4. **Right-click `booking` database** → **Query Tool**
5. **Copy and paste this SQL:**
   ```sql
   -- Make booking_manager the owner of tables
   ALTER TABLE users OWNER TO booking_manager;
   ALTER TABLE restaurant_tables OWNER TO booking_manager;
   ALTER TABLE bookings OWNER TO booking_manager;
   
   -- Make booking_manager the owner of sequences
   ALTER SEQUENCE users_id_seq OWNER TO booking_manager;
   ALTER SEQUENCE restaurant_tables_id_seq OWNER TO booking_manager;
   ALTER SEQUENCE bookings_id_seq OWNER TO booking_manager;
   
   -- Grant schema access (optional but recommended)
   GRANT USAGE ON SCHEMA public TO booking_manager;
   GRANT ALL ON SCHEMA public TO booking_manager;
   ```
6. **Click Execute (F5)** - You should see "Query returned successfully"
7. **Now try running `python ui_app.py` again**

**Alternative: Make booking_manager the database owner**
```sql
-- As postgres superuser in Query Tool:
ALTER DATABASE booking OWNER TO booking_manager;

-- Then grant schema permissions:
GRANT ALL ON SCHEMA public TO booking_manager;
```

**Method 4: Manual SQL commands (if above methods don't work)**
```sql
-- Run as postgres superuser:
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO booking_manager;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO booking_manager;
GRANT USAGE ON SCHEMA public TO booking_manager;
```

#### 6. `psycopg2.IntegrityError: duplicate key value violates unique constraint`

**Solution:**
- This is expected behavior - the database prevents duplicate entries
- For bookings, this means the table is already booked for that time window
- Check the application error message for details

#### 7. Connection timeout errors

**Solution:**
- Check network connectivity
- Verify PostgreSQL server is accessible
- Check if PostgreSQL is configured to accept connections (check `pg_hba.conf`)

### General Troubleshooting Tips

1. **Test database connection:**
   ```python
   from postgres_driver import self_test
   self_test()
   ```

2. **Verify environment variables are set:**
   ```python
   import os
   print(os.environ.get('DB_HOST'))
   print(os.environ.get('DB_NAME'))
   # etc.
   ```

3. **Check PostgreSQL logs:**
   - **Windows:** Usually in `C:\Program Files\PostgreSQL\<version>\data\log\`
   - **Linux:** `/var/log/postgresql/`
   - **macOS:** Check with `pg_ctl -D /usr/local/var/postgres -l logfile start`

4. **Verify schema is loaded:**
   ```sql
   \dt  -- List tables in psql
   SELECT * FROM users;  -- Should return seed data
   ```

## Development Notes

- The application uses standard library + psycopg2 only (no frameworks)
- Database schema includes EXCLUDE constraint for preventing overlapping bookings
- All validation happens at both application and database levels
- The UI uses Tkinter (included with Python)
