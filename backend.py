"""Backend logic for the restaurant booking system."""

from datetime import datetime
from typing import Optional
import psycopg2
from postgres_driver import PostgresDriver
from entities.user import User
from entities.table import Table
from entities.booking import Booking


class Backend:
    """Handles all business logic for the booking system."""
    
    def __init__(self, db_driver=None):
        """Initialize backend with database driver.
        
        Args:
            db_driver: PostgresDriver instance (optional)
        """
        self.db = db_driver or PostgresDriver()
    
    # User CRUD methods
    
    def create_user(self, name, phone=None):
        """Create a new user.
        
        Args:
            name: User's full name
            phone: User's phone number (optional)
            
        Returns:
            User: Created user instance
            
        Raises:
            ValueError: If validation fails
        """
        if not name or not name.strip():
            raise ValueError("User name cannot be empty")
        
        user = User(name=name.strip(), phone=phone)
        user.validate()
        
        with self.db:
            params = user.to_insert_params()
            self.db.execute(
                "INSERT INTO users (name, phone) VALUES (%s, %s) RETURNING id, name, phone, created_at",
                params
            )
            row = self.db.cursor.fetchone()
            return User.from_row(row)
    
    def list_users(self):
        """List all users.
        
        Returns:
            list[User]: List of all users
        """
        with self.db:
            rows = self.db.fetchall("SELECT id, name, phone, created_at FROM users ORDER BY id")
            return [User.from_row(row) for row in rows]
    
    def delete_user(self, user_id):
        """Delete a user by ID.
        
        Args:
            user_id: ID of the user to delete
            
        Raises:
            ValueError: If user_id is invalid
        """
        if not user_id or user_id <= 0:
            raise ValueError("Invalid user_id: must be a positive integer")
        
        with self.db:
            # Check if user exists
            user_row = self.db.fetchone("SELECT id FROM users WHERE id = %s", (user_id,))
            if not user_row:
                raise ValueError(f"User with id {user_id} not found")
            
            # Delete user (bookings will cascade)
            self.db.execute("DELETE FROM users WHERE id = %s", (user_id,))
    
    # Table CRUD methods
    
    def create_table(self, table_number, seats):
        """Create a new table.
        
        Args:
            table_number: Table number (must be unique)
            seats: Number of seats (must be > 0)
            
        Returns:
            Table: Created table instance
            
        Raises:
            ValueError: If validation fails or table_number already exists
        """
        if not table_number or table_number <= 0:
            raise ValueError("Table number must be greater than 0")
        
        if not seats or seats <= 0:
            raise ValueError("Table seats must be greater than 0")
        
        table = Table(table_number=table_number, seats=seats, is_active=True)
        table.validate()
        
        with self.db:
            # Check if table_number already exists
            existing = self.db.fetchone("SELECT id FROM restaurant_tables WHERE table_number = %s", (table_number,))
            if existing:
                raise ValueError(f"Table number {table_number} already exists")
            
            params = table.to_insert_params()
            self.db.execute(
                "INSERT INTO restaurant_tables (table_number, seats, is_active) VALUES (%s, %s, %s) RETURNING id, table_number, seats, is_active",
                params
            )
            row = self.db.cursor.fetchone()
            return Table.from_row(row)
    
    def list_tables(self, active_only=True):
        """List all tables, optionally filtered by active status.
        
        Args:
            active_only: If True, only return active tables
            
        Returns:
            list[Table]: List of tables
        """
        with self.db:
            if active_only:
                rows = self.db.fetchall(
                    "SELECT id, table_number, seats, is_active FROM restaurant_tables WHERE is_active = TRUE ORDER BY table_number"
                )
            else:
                rows = self.db.fetchall(
                    "SELECT id, table_number, seats, is_active FROM restaurant_tables ORDER BY table_number"
                )
            return [Table.from_row(row) for row in rows]
    
    def set_table_active(self, table_id, is_active: bool):
        """Set table active/inactive status.
        
        Args:
            table_id: ID of the table
            is_active: Active status (True or False)
            
        Raises:
            ValueError: If table_id is invalid or table not found
        """
        if not table_id or table_id <= 0:
            raise ValueError("Invalid table_id: must be a positive integer")
        
        with self.db:
            # Check if table exists
            table_row = self.db.fetchone("SELECT id FROM restaurant_tables WHERE id = %s", (table_id,))
            if not table_row:
                raise ValueError(f"Table with id {table_id} not found")
            
            self.db.execute("UPDATE restaurant_tables SET is_active = %s WHERE id = %s", (is_active, table_id))
    
    # Booking CRUD methods
    
    def is_table_available(self, table_id, start_time, end_time):
        """Check if a table is available for the given time window.
        
        Args:
            table_id: ID of the table to check
            start_time: Booking start time (datetime)
            end_time: Booking end time (datetime)
            
        Returns:
            bool: True if table is available, False if there's an overlap
            
        Raises:
            ValueError: If inputs are invalid
        """
        if not table_id or table_id <= 0:
            raise ValueError("Invalid table_id: must be a positive integer")
        
        if not isinstance(start_time, datetime):
            raise ValueError("start_time must be a datetime object")
        
        if not isinstance(end_time, datetime):
            raise ValueError("end_time must be a datetime object")
        
        if end_time <= start_time:
            raise ValueError("end_time must be after start_time")
        
        with self.db:
            # Check for overlapping bookings: existing.start < new_end AND existing.end > new_start
            # This checks all bookings (not just future ones) for correctness
            rows = self.db.fetchall(
                "SELECT id, start_time, end_time FROM bookings WHERE table_id = %s AND start_time < %s AND end_time > %s",
                (table_id, end_time, start_time)
            )
            
            # If any overlapping booking exists, table is not available
            return len(rows) == 0
    
    def find_available_tables(self, start_time, end_time, min_seats=1):
        """Find all available tables for the given time window.
        
        Args:
            start_time: Booking start time (datetime)
            end_time: Booking end time (datetime)
            min_seats: Minimum number of seats required (default: 1)
            
        Returns:
            list[Table]: List of available tables that meet the criteria
            
        Raises:
            ValueError: If inputs are invalid
        """
        if not isinstance(start_time, datetime):
            raise ValueError("start_time must be a datetime object")
        
        if not isinstance(end_time, datetime):
            raise ValueError("end_time must be a datetime object")
        
        if end_time <= start_time:
            raise ValueError("end_time must be after start_time")
        
        if not min_seats or min_seats <= 0:
            raise ValueError("min_seats must be greater than 0")
        
        with self.db:
            # Single efficient query: finds active tables with enough seats
            # that don't have overlapping bookings
            # Overlap logic: existing.start < new_end AND existing.end > new_start
            rows = self.db.fetchall(
                """SELECT DISTINCT t.id, t.table_number, t.seats, t.is_active
                   FROM restaurant_tables t
                   WHERE t.is_active = TRUE
                     AND t.seats >= %s
                     AND NOT EXISTS (
                         SELECT 1 FROM bookings b
                         WHERE b.table_id = t.id
                           AND b.start_time < %s
                           AND b.end_time > %s
                     )
                   ORDER BY t.table_number""",
                (min_seats, end_time, start_time)
            )
            
            return [Table.from_row(row) for row in rows]
    
    def create_booking(self, user_id, table_id, start_time, end_time, guests, note=None):
        """Create a new booking.
        
        Args:
            user_id: ID of the user making the booking
            table_id: ID of the table to book
            start_time: Booking start time (datetime)
            end_time: Booking end time (datetime)
            guests: Number of guests (must be > 0)
            note: Optional note for the booking
            
        Returns:
            Booking: Created booking instance
            
        Raises:
            ValueError: If validation fails or user/table not found
        """
        if not user_id or user_id <= 0:
            raise ValueError("Invalid user_id: must be a positive integer")
        
        if not table_id or table_id <= 0:
            raise ValueError("Invalid table_id: must be a positive integer")
        
        if not guests or guests <= 0:
            raise ValueError("Guests must be greater than 0")
        
        if not isinstance(start_time, datetime):
            raise ValueError("start_time must be a datetime object")
        
        if not isinstance(end_time, datetime):
            raise ValueError("end_time must be a datetime object")
        
        if end_time <= start_time:
            raise ValueError("end_time must be after start_time")
        
        booking = Booking(user_id=user_id, table_id=table_id, start_time=start_time, end_time=end_time, guests=guests, note=note)
        booking.validate()
        
        with self.db:
            # Check if user exists
            user_row = self.db.fetchone("SELECT id FROM users WHERE id = %s", (user_id,))
            if not user_row:
                raise ValueError(f"User with id {user_id} not found")
            
            # Check if table exists and is active
            table_row = self.db.fetchone("SELECT id, seats FROM restaurant_tables WHERE id = %s AND is_active = TRUE", (table_id,))
            if not table_row:
                raise ValueError(f"Table with id {table_id} not found or not active")
            
            # Check if guests fit table capacity
            if guests > table_row['seats']:
                raise ValueError(f"Guests ({guests}) exceeds table capacity ({table_row['seats']})")
            
            # Check if table is available for the time window (application-level check)
            if not self.is_table_available(table_id, start_time, end_time):
                raise ValueError("Table is already booked for that time window")
            
            params = booking.to_insert_params()
            try:
                self.db.execute(
                    "INSERT INTO bookings (user_id, table_id, start_time, end_time, guests, note) VALUES (%s, %s, %s, %s, %s, %s) RETURNING id, user_id, table_id, start_time, end_time, guests, note, created_at",
                    params
                )
                row = self.db.cursor.fetchone()
                return Booking.from_row(row)
            except psycopg2.IntegrityError:
                # Database-level EXCLUDE constraint violation (ultimate safety net)
                # Return the same error message for consistency
                raise ValueError("Table is already booked for that time window")
    
    def list_bookings(self, from_dt=None, to_dt=None):
        """List all bookings, optionally filtered by time window.
        
        Args:
            from_dt: Optional start datetime for filtering (bookings with start_time >= from_dt)
            to_dt: Optional end datetime for filtering (bookings with start_time <= to_dt)
            
        Returns:
            list[Booking]: List of bookings
        """
        with self.db:
            if from_dt and to_dt:
                if not isinstance(from_dt, datetime) or not isinstance(to_dt, datetime):
                    raise ValueError("from_dt and to_dt must be datetime objects")
                rows = self.db.fetchall(
                    "SELECT id, user_id, table_id, start_time, end_time, guests, note, created_at FROM bookings WHERE start_time >= %s AND start_time <= %s ORDER BY start_time",
                    (from_dt, to_dt)
                )
            elif from_dt:
                if not isinstance(from_dt, datetime):
                    raise ValueError("from_dt must be a datetime object")
                rows = self.db.fetchall(
                    "SELECT id, user_id, table_id, start_time, end_time, guests, note, created_at FROM bookings WHERE start_time >= %s ORDER BY start_time",
                    (from_dt,)
                )
            elif to_dt:
                if not isinstance(to_dt, datetime):
                    raise ValueError("to_dt must be a datetime object")
                rows = self.db.fetchall(
                    "SELECT id, user_id, table_id, start_time, end_time, guests, note, created_at FROM bookings WHERE start_time <= %s ORDER BY start_time",
                    (to_dt,)
                )
            else:
                rows = self.db.fetchall(
                    "SELECT id, user_id, table_id, start_time, end_time, guests, note, created_at FROM bookings ORDER BY start_time"
                )
            return [Booking.from_row(row) for row in rows]
    
    def list_bookings_for_user(self, user_id):
        """List all bookings for a specific user.
        
        Args:
            user_id: ID of the user
            
        Returns:
            list[Booking]: List of bookings for the user
            
        Raises:
            ValueError: If user_id is invalid
        """
        if not user_id or user_id <= 0:
            raise ValueError("Invalid user_id: must be a positive integer")
        
        with self.db:
            rows = self.db.fetchall(
                "SELECT id, user_id, table_id, start_time, end_time, guests, note, created_at FROM bookings WHERE user_id = %s ORDER BY start_time",
                (user_id,)
            )
            return [Booking.from_row(row) for row in rows]
    
    def cancel_booking(self, booking_id):
        """Cancel a booking by deleting it.
        
        Args:
            booking_id: ID of the booking to cancel
            
        Raises:
            ValueError: If booking_id is invalid or booking not found
        """
        if not booking_id or booking_id <= 0:
            raise ValueError("Invalid booking_id: must be a positive integer")
        
        with self.db:
            # Check if booking exists
            booking_row = self.db.fetchone("SELECT id FROM bookings WHERE id = %s", (booking_id,))
            if not booking_row:
                raise ValueError(f"Booking with id {booking_id} not found")
            
            self.db.execute("DELETE FROM bookings WHERE id = %s", (booking_id,))


if __name__ == '__main__':
    # Example usage
    print("=== Backend Example ===")
    
    backend = Backend()
    
    try:
        # Create a user
        print("\n1. Creating user...")
        user = backend.create_user("Alice Johnson", "+1-555-1234")
        print(f"   Created user: {user}")
        
        # List tables
        print("\n2. Listing tables...")
        tables = backend.list_tables(active_only=True)
        print(f"   Found {len(tables)} active tables:")
        for table in tables[:5]:  # Show first 5
            print(f"   - Table {table.table_number}: {table.seats} seats")
        
        if tables:
            # Make a booking
            print("\n3. Creating booking...")
            from datetime import datetime, timedelta
            
            start = datetime.now().replace(hour=18, minute=0, second=0, microsecond=0)
            if start < datetime.now():
                start += timedelta(days=1)
            end = start + timedelta(hours=2)
            
            booking = backend.create_booking(
                user_id=user.id,
                table_id=tables[0].id,
                start_time=start,
                end_time=end,
                guests=2,
                note="Window seat preferred"
            )
            print(f"   Created booking: {booking}")
            print(f"   - Table {booking.table_id}, {booking.guests} guests")
            print(f"   - Time: {booking.start_time} to {booking.end_time}")
        
        # List user bookings
        print("\n4. Listing user bookings...")
        user_bookings = backend.list_bookings_for_user(user.id)
        print(f"   User has {len(user_bookings)} booking(s):")
        for b in user_bookings:
            print(f"   - Booking {b.id}: Table {b.table_id}, {b.guests} guests")
        
        # List all bookings
        print("\n5. Listing all bookings...")
        all_bookings = backend.list_bookings()
        print(f"   Total bookings: {len(all_bookings)}")
        
    except Exception as e:
        print(f"\nError: {e}")
