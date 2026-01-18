"""PostgreSQL database driver for the restaurant booking system."""

import psycopg2
from psycopg2.extras import RealDictCursor
from config import build_dsn


class PostgresDriver:
    """Handles all database operations with transaction support."""
    
    def __init__(self):
        """Initialize database driver."""
        self.connection = None
        self.cursor = None
    
    def connect(self):
        """Establish connection to PostgreSQL database.
        
        Raises:
            psycopg2.Error: If connection fails
        """
        if self.connection is None or self.connection.closed:
            dsn = build_dsn()
            self.connection = psycopg2.connect(dsn)
            self.cursor = self.connection.cursor(cursor_factory=RealDictCursor)
    
    def close(self):
        """Close database connection and cursor."""
        if self.cursor:
            self.cursor.close()
            self.cursor = None
        if self.connection and not self.connection.closed:
            self.connection.close()
            self.connection = None
    
    def execute(self, sql, params=None):
        """Execute a SQL statement (INSERT, UPDATE, DELETE).
        
        Args:
            sql: SQL statement string with parameter placeholders (%s)
            params: Optional tuple or dict of parameters for parameterized query
        
        Raises:
            psycopg2.Error: If execution fails
        """
        if self.connection is None or self.connection.closed:
            self.connect()
        
        if params:
            self.cursor.execute(sql, params)
        else:
            self.cursor.execute(sql)
    
    def fetchone(self, sql, params=None):
        """Execute a SELECT query and return a single row.
        
        Args:
            sql: SQL query string with parameter placeholders (%s)
            params: Optional tuple or dict of parameters for parameterized query
        
        Returns:
            dict|None: Dictionary representing a row, or None if no rows found
        
        Raises:
            psycopg2.Error: If execution fails
        """
        if self.connection is None or self.connection.closed:
            self.connect()
        
        if params:
            self.cursor.execute(sql, params)
        else:
            self.cursor.execute(sql)
        
        return self.cursor.fetchone()
    
    def fetchall(self, sql, params=None):
        """Execute a SELECT query and return all rows.
        
        Args:
            sql: SQL query string with parameter placeholders (%s)
            params: Optional tuple or dict of parameters for parameterized query
        
        Returns:
            list[dict]: List of dictionaries representing rows
        
        Raises:
            psycopg2.Error: If execution fails
        """
        if self.connection is None or self.connection.closed:
            self.connect()
        
        if params:
            self.cursor.execute(sql, params)
        else:
            self.cursor.execute(sql)
        
        return self.cursor.fetchall()
    
    def __enter__(self):
        """Context manager entry - opens connection."""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - commits on success, rolls back on error."""
        if self.connection and not self.connection.closed:
            if exc_type is None:
                # No exception occurred, commit transaction
                self.connection.commit()
            else:
                # Exception occurred, rollback transaction
                self.connection.rollback()
        
        self.close()
        return False  # Don't suppress exceptions


def self_test():
    """Self-test function that executes SELECT 1 to verify database connectivity.
    
    This function is not run on import. Call it manually to test the driver.
    
    Example:
        >>> from postgres_driver import self_test
        >>> self_test()
    """
    try:
        with PostgresDriver() as db:
            result = db.fetchone("SELECT 1 as test_value")
            if result and result['test_value'] == 1:
                print("✓ PostgresDriver self-test passed")
                return True
            else:
                print("✗ PostgresDriver self-test failed: unexpected result")
                return False
    except Exception as e:
        print(f"✗ PostgresDriver self-test failed: {e}")
        return False


if __name__ == '__main__':
    # Run self-test when executed directly
    self_test()
