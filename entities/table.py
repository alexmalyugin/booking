"""Table entity for the restaurant booking system."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Table:
    """Represents a dining table in the restaurant."""
    id: Optional[int] = None
    table_number: int = 0
    seats: int = 0
    is_active: bool = True
    
    def validate(self):
        """Validate table data.
        
        Raises:
            ValueError: If validation fails
        """
        if self.seats <= 0:
            raise ValueError("Table seats must be greater than 0")
        if self.table_number <= 0:
            raise ValueError("Table number must be greater than 0")
    
    @classmethod
    def from_row(cls, row: dict):
        """Create Table instance from database row.
        
        Args:
            row: Dictionary containing table data from database
            
        Returns:
            Table: Table instance
        """
        return cls(
            id=row.get('id'),
            table_number=row.get('table_number', 0),
            seats=row.get('seats', 0),
            is_active=row.get('is_active', True)
        )
    
    def to_insert_params(self):
        """Get parameters for INSERT query.
        
        Returns:
            tuple: (table_number, seats, is_active) for parameterized insert
        """
        return (self.table_number, self.seats, self.is_active)
