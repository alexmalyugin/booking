"""Booking entity for the restaurant booking system."""

from dataclasses import dataclass
from typing import Optional
from datetime import datetime


@dataclass
class Booking:
    """Represents a table reservation booking."""
    id: Optional[int] = None
    user_id: int = 0
    table_id: int = 0
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    guests: int = 0
    note: Optional[str] = None
    created_at: Optional[datetime] = None
    
    def validate(self):
        """Validate booking data.
        
        Raises:
            ValueError: If validation fails
        """
        if self.guests <= 0:
            raise ValueError("Booking guests must be greater than 0")
        if self.start_time is None or self.end_time is None:
            raise ValueError("Booking start_time and end_time must be provided")
        if self.end_time <= self.start_time:
            raise ValueError("Booking end_time must be after start_time")
    
    @classmethod
    def from_row(cls, row: dict):
        """Create Booking instance from database row.
        
        Args:
            row: Dictionary containing booking data from database
            
        Returns:
            Booking: Booking instance
        """
        # Handle datetime conversion - psycopg2 may return datetime objects or strings
        start_time = row.get('start_time')
        end_time = row.get('end_time')
        created_at = row.get('created_at')
        
        # Convert string timestamps to datetime if needed
        if isinstance(start_time, str):
            start_time = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
        if isinstance(end_time, str):
            end_time = datetime.fromisoformat(end_time.replace('Z', '+00:00'))
        if isinstance(created_at, str):
            created_at = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
        
        return cls(
            id=row.get('id'),
            user_id=row.get('user_id', 0),
            table_id=row.get('table_id', 0),
            start_time=start_time,
            end_time=end_time,
            guests=row.get('guests', 0),
            note=row.get('note'),
            created_at=created_at
        )
    
    def to_insert_params(self):
        """Get parameters for INSERT query.
        
        Returns:
            tuple: (user_id, table_id, start_time, end_time, guests, note) for parameterized insert
        """
        return (self.user_id, self.table_id, self.start_time, self.end_time, self.guests, self.note)
