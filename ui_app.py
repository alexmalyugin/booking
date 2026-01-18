"""Tkinter GUI for the restaurant booking system."""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
from backend import Backend


# Utility functions for parsing user input
def parse_datetime(datetime_str, field_name="datetime"):
    """Parse datetime string in YYYY-MM-DD HH:MM format.
    
    Args:
        datetime_str: String to parse
        field_name: Name of the field for error messages
        
    Returns:
        datetime: Parsed datetime object
        
    Raises:
        ValueError: If parsing fails with friendly message
    """
    if not datetime_str or not datetime_str.strip():
        raise ValueError(f"{field_name} cannot be empty")
    
    datetime_str = datetime_str.strip()
    try:
        return datetime.strptime(datetime_str, "%Y-%m-%d %H:%M")
    except ValueError:
        raise ValueError(f"Invalid {field_name} format. Please use YYYY-MM-DD HH:MM (e.g., 2024-12-25 18:30)")


def parse_int(int_str, field_name="number"):
    """Parse integer from string.
    
    Args:
        int_str: String to parse
        field_name: Name of the field for error messages
        
    Returns:
        int: Parsed integer
        
    Raises:
        ValueError: If parsing fails with friendly message
    """
    if not int_str or not int_str.strip():
        raise ValueError(f"{field_name} cannot be empty")
    
    int_str = int_str.strip()
    try:
        value = int(int_str)
        if value <= 0:
            raise ValueError(f"{field_name} must be greater than 0")
        return value
    except ValueError as e:
        if "must be greater than 0" in str(e):
            raise
        raise ValueError(f"Invalid {field_name}. Please enter a valid whole number (e.g., 4)")


class BookingApp:
    """Main application window."""
    
    def __init__(self, root):
        """Initialize the application."""
        self.root = root
        self.root.title("Restaurant Booking System")
        self.root.geometry("800x700")
        
        self.backend = Backend()
        self.connection_status = "Unknown"
        
        # Top section: Connection status and Refresh
        top_frame = tk.Frame(root)
        top_frame.pack(pady=10)
        
        self.status_label = tk.Label(top_frame, text="Status: Unknown", font=("Arial", 10))
        self.status_label.pack(side=tk.LEFT, padx=10)
        
        refresh_btn = tk.Button(top_frame, text="Refresh", command=self.check_connection)
        refresh_btn.pack(side=tk.LEFT, padx=5)
        
        # Notebook with tabs
        notebook = ttk.Notebook(root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Users tab
        users_frame = tk.Frame(notebook)
        notebook.add(users_frame, text="Users")
        self.create_users_tab(users_frame)
        
        # Tables tab
        tables_frame = tk.Frame(notebook)
        notebook.add(tables_frame, text="Tables")
        self.create_tables_tab(tables_frame)
        
        # Bookings tab
        bookings_frame = tk.Frame(notebook)
        notebook.add(bookings_frame, text="Bookings")
        self.create_bookings_tab(bookings_frame)
        
        # Check connection on startup
        self.check_connection()
    
    def check_connection(self):
        """Check database connection status."""
        try:
            users = self.backend.list_users()
            self.connection_status = "Connected"
            self.status_label.config(text="Status: Connected", fg="green")
        except Exception as e:
            self.connection_status = "Error"
            self.status_label.config(text=f"Status: Error - {str(e)}", fg="red")
    
    # Users Tab
    def create_users_tab(self, parent):
        """Create the Users tab."""
        # Listbox for users
        list_frame = tk.Frame(parent)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Label(list_frame, text="Users:", font=("Arial", 12, "bold")).pack(anchor=tk.W)
        
        self.users_listbox = tk.Listbox(list_frame, height=15)
        self.users_listbox.pack(fill=tk.BOTH, expand=True, pady=5)
        
        scrollbar = tk.Scrollbar(self.users_listbox)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.users_listbox.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.users_listbox.yview)
        
        # Add user form
        form_frame = tk.Frame(parent)
        form_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(form_frame, text="Name:").grid(row=0, column=0, sticky=tk.W, padx=5)
        self.user_name_entry = tk.Entry(form_frame, width=30)
        self.user_name_entry.grid(row=0, column=1, padx=5)
        
        tk.Label(form_frame, text="Phone:").grid(row=1, column=0, sticky=tk.W, padx=5)
        self.user_phone_entry = tk.Entry(form_frame, width=30)
        self.user_phone_entry.grid(row=1, column=1, padx=5)
        
        btn_frame = tk.Frame(parent)
        btn_frame.pack(pady=5)
        
        add_user_btn = tk.Button(btn_frame, text="Add User", command=self.add_user)
        add_user_btn.pack(side=tk.LEFT, padx=5)
        
        delete_user_btn = tk.Button(btn_frame, text="Delete Selected", command=self.delete_user)
        delete_user_btn.pack(side=tk.LEFT, padx=5)
        
        refresh_users_btn = tk.Button(btn_frame, text="Refresh", command=self.refresh_users)
        refresh_users_btn.pack(side=tk.LEFT, padx=5)
        
        self.refresh_users()
    
    def refresh_users(self):
        """Refresh the users list."""
        try:
            users = self.backend.list_users()
            self.users_listbox.delete(0, tk.END)
            for user in users:
                display = f"ID: {user.id} | {user.name} | {user.phone or 'No phone'}"
                self.users_listbox.insert(tk.END, display)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load users: {str(e)}")
    
    def add_user(self):
        """Add a new user."""
        try:
            name = self.user_name_entry.get().strip()
            phone = self.user_phone_entry.get().strip() or None
            
            if not name:
                messagebox.showerror("Error", "Name cannot be empty")
                return
            
            self.backend.create_user(name, phone)
            self.user_name_entry.delete(0, tk.END)
            self.user_phone_entry.delete(0, tk.END)
            self.refresh_users()
            messagebox.showinfo("Success", "User added successfully")
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def delete_user(self):
        """Delete selected user."""
        try:
            selection = self.users_listbox.curselection()
            if not selection:
                messagebox.showerror("Error", "Please select a user to delete")
                return
            
            selected_text = self.users_listbox.get(selection[0])
            # Extract ID from "ID: 1 | ..."
            user_id = int(selected_text.split("|")[0].split(":")[1].strip())
            
            self.backend.delete_user(user_id)
            self.refresh_users()
            messagebox.showinfo("Success", "User deleted successfully")
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    # Tables Tab
    def create_tables_tab(self, parent):
        """Create the Tables tab."""
        # Listbox for tables
        list_frame = tk.Frame(parent)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Label(list_frame, text="Tables:", font=("Arial", 12, "bold")).pack(anchor=tk.W)
        
        self.tables_listbox = tk.Listbox(list_frame, height=15)
        self.tables_listbox.pack(fill=tk.BOTH, expand=True, pady=5)
        
        scrollbar = tk.Scrollbar(self.tables_listbox)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tables_listbox.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.tables_listbox.yview)
        
        # Add table form
        form_frame = tk.Frame(parent)
        form_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(form_frame, text="Table Number:").grid(row=0, column=0, sticky=tk.W, padx=5)
        self.table_number_entry = tk.Entry(form_frame, width=20)
        self.table_number_entry.grid(row=0, column=1, padx=5)
        
        tk.Label(form_frame, text="Seats:").grid(row=0, column=2, sticky=tk.W, padx=5)
        self.table_seats_entry = tk.Entry(form_frame, width=20)
        self.table_seats_entry.grid(row=0, column=3, padx=5)
        
        btn_frame = tk.Frame(parent)
        btn_frame.pack(pady=5)
        
        add_table_btn = tk.Button(btn_frame, text="Add Table", command=self.add_table)
        add_table_btn.pack(side=tk.LEFT, padx=5)
        
        toggle_active_btn = tk.Button(btn_frame, text="Toggle Active", command=self.toggle_table_active)
        toggle_active_btn.pack(side=tk.LEFT, padx=5)
        
        refresh_tables_btn = tk.Button(btn_frame, text="Refresh", command=self.refresh_tables)
        refresh_tables_btn.pack(side=tk.LEFT, padx=5)
        
        self.refresh_tables()
    
    def refresh_tables(self):
        """Refresh the tables list."""
        try:
            tables = self.backend.list_tables(active_only=False)
            self.tables_listbox.delete(0, tk.END)
            for table in tables:
                status = "Active" if table.is_active else "Inactive"
                display = f"ID: {table.id} | Table #{table.table_number} | {table.seats} seats | {status}"
                self.tables_listbox.insert(tk.END, display)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load tables: {str(e)}")
    
    def add_table(self):
        """Add a new table."""
        try:
            table_number = int(self.table_number_entry.get().strip())
            seats = int(self.table_seats_entry.get().strip())
            
            self.backend.create_table(table_number, seats)
            self.table_number_entry.delete(0, tk.END)
            self.table_seats_entry.delete(0, tk.END)
            self.refresh_tables()
            messagebox.showinfo("Success", "Table added successfully")
        except ValueError as e:
            messagebox.showerror("Error", "Invalid input: table_number and seats must be integers")
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def toggle_table_active(self):
        """Toggle active status of selected table."""
        try:
            selection = self.tables_listbox.curselection()
            if not selection:
                messagebox.showerror("Error", "Please select a table")
                return
            
            selected_text = self.tables_listbox.get(selection[0])
            # Extract ID from "ID: 1 | ..."
            table_id = int(selected_text.split("|")[0].split(":")[1].strip())
            
            # Get current status from display text
            status_text = selected_text.split("|")[-1].strip()
            new_status = status_text != "Active"
            
            self.backend.set_table_active(table_id, new_status)
            self.refresh_tables()
            messagebox.showinfo("Success", f"Table status updated to {'Active' if new_status else 'Inactive'}")
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    # Bookings Tab
    def create_bookings_tab(self, parent):
        """Create the Bookings tab."""
        # Create booking section
        create_frame = tk.LabelFrame(parent, text="Create Booking", padx=10, pady=10)
        create_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # User selection
        user_frame = tk.Frame(create_frame)
        user_frame.pack(fill=tk.X, pady=5)
        tk.Label(user_frame, text="User:").pack(side=tk.LEFT, padx=5)
        self.user_combo = ttk.Combobox(user_frame, width=30, state="readonly")
        self.user_combo.pack(side=tk.LEFT, padx=5)
        
        # Time inputs
        time_frame = tk.Frame(create_frame)
        time_frame.pack(fill=tk.X, pady=5)
        tk.Label(time_frame, text="Start Time (YYYY-MM-DD HH:MM):").pack(side=tk.LEFT, padx=5)
        self.start_time_entry = tk.Entry(time_frame, width=20)
        self.start_time_entry.pack(side=tk.LEFT, padx=5)
        
        tk.Label(time_frame, text="End Time (YYYY-MM-DD HH:MM):").pack(side=tk.LEFT, padx=5)
        self.end_time_entry = tk.Entry(time_frame, width=20)
        self.end_time_entry.pack(side=tk.LEFT, padx=5)
        
        # Guests
        guests_frame = tk.Frame(create_frame)
        guests_frame.pack(fill=tk.X, pady=5)
        tk.Label(guests_frame, text="Guests:").pack(side=tk.LEFT, padx=5)
        self.guests_entry = tk.Entry(guests_frame, width=10)
        self.guests_entry.pack(side=tk.LEFT, padx=5)
        
        # Find available tables button
        find_btn = tk.Button(create_frame, text="Find Available Tables", command=self.find_available_tables)
        find_btn.pack(pady=5)
        
        # Available tables listbox
        tables_frame = tk.Frame(create_frame)
        tables_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        tk.Label(tables_frame, text="Available Tables:").pack(anchor=tk.W)
        self.available_tables_listbox = tk.Listbox(tables_frame, height=5)
        self.available_tables_listbox.pack(fill=tk.BOTH, expand=True)
        
        # Create booking button
        create_booking_btn = tk.Button(create_frame, text="Create Booking", command=self.create_booking)
        create_booking_btn.pack(pady=5)
        
        # Existing bookings section
        bookings_frame = tk.LabelFrame(parent, text="Existing Bookings", padx=10, pady=10)
        bookings_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Filter buttons
        filter_frame = tk.Frame(bookings_frame)
        filter_frame.pack(fill=tk.X, pady=5)
        tk.Label(filter_frame, text="Filter:", font=("Arial", 9)).pack(side=tk.LEFT, padx=5)
        
        filter_today_btn = tk.Button(filter_frame, text="Today", command=self.filter_bookings_today)
        filter_today_btn.pack(side=tk.LEFT, padx=2)
        
        filter_next7_btn = tk.Button(filter_frame, text="Next 7 days", command=self.filter_bookings_next7)
        filter_next7_btn.pack(side=tk.LEFT, padx=2)
        
        filter_all_btn = tk.Button(filter_frame, text="All", command=self.filter_bookings_all)
        filter_all_btn.pack(side=tk.LEFT, padx=2)
        
        self.bookings_listbox = tk.Listbox(bookings_frame, height=10)
        self.bookings_listbox.pack(fill=tk.BOTH, expand=True, pady=5)
        
        btn_frame = tk.Frame(bookings_frame)
        btn_frame.pack(pady=5)
        
        refresh_bookings_btn = tk.Button(btn_frame, text="Refresh", command=self.filter_bookings_all)
        refresh_bookings_btn.pack(side=tk.LEFT, padx=5)
        
        cancel_booking_btn = tk.Button(btn_frame, text="Cancel Selected", command=self.cancel_booking)
        cancel_booking_btn.pack(side=tk.LEFT, padx=5)
        
        self.refresh_users_combo()
        # Initialize with "All" filter
        self.filter_bookings_all()
    
    def refresh_users_combo(self):
        """Refresh user dropdown."""
        try:
            users = self.backend.list_users()
            user_names = [f"{user.id}: {user.name}" for user in users]
            self.user_combo['values'] = user_names
            if user_names:
                self.user_combo.current(0)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load users: {str(e)}")
    
    def find_available_tables(self):
        """Find available tables for given time window."""
        try:
            start_str = self.start_time_entry.get().strip()
            end_str = self.end_time_entry.get().strip()
            guests_str = self.guests_entry.get().strip()
            
            if not start_str:
                messagebox.showerror("Error", "Please enter start time")
                return
            
            if not guests_str:
                messagebox.showerror("Error", "Please enter number of guests")
                return
            
            # Parse start time
            start_time = parse_datetime(start_str, "Start time")
            
            # Parse end time or default to +90 minutes
            if end_str:
                end_time = parse_datetime(end_str, "End time")
            else:
                end_time = start_time + timedelta(minutes=90)
                # Auto-fill the end_time field
                self.end_time_entry.delete(0, tk.END)
                self.end_time_entry.insert(0, end_time.strftime("%Y-%m-%d %H:%M"))
            
            # Validate end_time > start_time
            if end_time <= start_time:
                messagebox.showerror("Error", "End time must be after start time")
                return
            
            # Parse guests
            min_seats = parse_int(guests_str, "Guests")
            
            tables = self.backend.find_available_tables(start_time, end_time, min_seats)
            self.available_tables_listbox.delete(0, tk.END)
            for table in tables:
                display = f"ID: {table.id} | Table #{table.table_number} | {table.seats} seats"
                self.available_tables_listbox.insert(tk.END, display)
            
            if not tables:
                messagebox.showinfo("Info", "No available tables found for the specified time and party size")
        except ValueError as e:
            messagebox.showerror("Error", str(e))
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def create_booking(self):
        """Create a new booking."""
        try:
            # Get user
            user_selection = self.user_combo.get()
            if not user_selection:
                messagebox.showerror("Error", "Please select a user")
                return
            try:
                user_id = int(user_selection.split(":")[0])
            except (ValueError, IndexError):
                messagebox.showerror("Error", "Invalid user selection")
                return
            
            # Get table
            table_selection = self.available_tables_listbox.curselection()
            if not table_selection:
                messagebox.showerror("Error", "Please select an available table")
                return
            try:
                selected_text = self.available_tables_listbox.get(table_selection[0])
                table_id = int(selected_text.split("|")[0].split(":")[1].strip())
            except (ValueError, IndexError):
                messagebox.showerror("Error", "Invalid table selection")
                return
            
            # Get and parse times
            start_str = self.start_time_entry.get().strip()
            end_str = self.end_time_entry.get().strip()
            guests_str = self.guests_entry.get().strip()
            
            if not start_str:
                messagebox.showerror("Error", "Please enter start time")
                return
            
            if not guests_str:
                messagebox.showerror("Error", "Please enter number of guests")
                return
            
            # Parse start time
            start_time = parse_datetime(start_str, "Start time")
            
            # Parse end time or default to +90 minutes
            if end_str:
                end_time = parse_datetime(end_str, "End time")
            else:
                end_time = start_time + timedelta(minutes=90)
            
            # Validate end_time > start_time in UI before calling backend
            if end_time <= start_time:
                messagebox.showerror("Error", "End time must be after start time")
                return
            
            # Parse guests
            guests = parse_int(guests_str, "Guests")
            
            # Create booking
            self.backend.create_booking(user_id, table_id, start_time, end_time, guests)
            
            # Clear form after successful creation
            self.start_time_entry.delete(0, tk.END)
            self.end_time_entry.delete(0, tk.END)
            self.guests_entry.delete(0, tk.END)
            self.available_tables_listbox.delete(0, tk.END)
            
            # Auto-refresh bookings list (keep current filter)
            # Get current filter state by checking if any filter buttons were recently clicked
            # For simplicity, refresh with current filter context - use the same filter that's active
            # Since we don't track filter state, just refresh all to be safe
            self.filter_bookings_all()
            
            messagebox.showinfo("Success", "Booking created successfully")
        except ValueError as e:
            messagebox.showerror("Error", str(e))
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def refresh_bookings(self, from_dt=None, to_dt=None):
        """Refresh the bookings list with optional date filters.
        
        Args:
            from_dt: Optional start datetime for filtering
            to_dt: Optional end datetime for filtering
        """
        try:
            bookings = self.backend.list_bookings(from_dt=from_dt, to_dt=to_dt)
            self.bookings_listbox.delete(0, tk.END)
            # Bookings are already sorted by start_time asc from backend
            for booking in bookings:
                start_str = booking.start_time.strftime("%Y-%m-%d %H:%M")
                end_str = booking.end_time.strftime("%Y-%m-%d %H:%M")
                display = f"ID: {booking.id} | User: {booking.user_id} | Table: {booking.table_id} | {start_str} to {end_str} | {booking.guests} guests"
                self.bookings_listbox.insert(tk.END, display)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load bookings: {str(e)}")
    
    def filter_bookings_today(self):
        """Filter bookings to show only today's bookings."""
        today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        today_end = datetime.now().replace(hour=23, minute=59, second=59, microsecond=999999)
        self.refresh_bookings(from_dt=today_start, to_dt=today_end)
    
    def filter_bookings_next7(self):
        """Filter bookings to show next 7 days."""
        now = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        next7_end = now + timedelta(days=7)
        self.refresh_bookings(from_dt=now, to_dt=next7_end)
    
    def filter_bookings_all(self):
        """Show all bookings (no filter)."""
        self.refresh_bookings()
    
    def cancel_booking(self):
        """Cancel selected booking."""
        try:
            selection = self.bookings_listbox.curselection()
            if not selection:
                messagebox.showerror("Error", "Please select a booking to cancel")
                return
            
            selected_text = self.bookings_listbox.get(selection[0])
            booking_id = int(selected_text.split("|")[0].split(":")[1].strip())
            
            self.backend.cancel_booking(booking_id)
            self.refresh_bookings()
            messagebox.showinfo("Success", "Booking cancelled successfully")
        except Exception as e:
            messagebox.showerror("Error", str(e))


def main():
    """Entry point for the application."""
    root = tk.Tk()
    app = BookingApp(root)
    root.mainloop()


if __name__ == '__main__':
    main()
