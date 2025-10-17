"""Mock authentication for testing purposes."""

def get_current_user():
    """Mock function to return a test user for API testing."""
    return {
        "id": "test_user_id_123",
        "email": "test@example.com",
        "full_name": "Test User"
    }