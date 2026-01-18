"""User entity for the restaurant booking system."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class User:
    """Represents a user in the system."""
    id: Optional[int] = None
    name: str = ""
    phone: Optional[str] = None
    created_at: Optional[str] = None
    
    def validate(self):
        """Validate user data.
        
        Raises:
            ValueError: If validation fails
        """
        if not self.name or not self.name.strip():
            raise ValueError("User name cannot be empty")
    
    @classmethod
    def from_row(cls, row: dict):
        """Create User instance from database row.
        
        Args:
            row: Dictionary containing user data from database
            
        Returns:
            User: User instance
        """
        return cls(
            id=row.get('id'),
            name=row.get('name', ''),
            phone=row.get('phone'),
            created_at=row.get('created_at')
        )
    
    def to_insert_params(self):
        """Get parameters for INSERT query.
        
        Returns:
            tuple: (name, phone) for parameterized insert
        """
        return (self.name, self.phone)
