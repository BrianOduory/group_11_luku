"""
Pytest configuration and fixtures for Electronics Shop API tests
"""

import pytest
from server import create_app
from server.models.database import db


class TestConfig:
    """Test configuration for Pytest"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = "test-jwt-secret-key"
    SECRET_KEY = "test-secret-key"
    WTF_CSRF_ENABLED = False


@pytest.fixture
def app():
    """Create and configure a new app instance for each test."""
    app = create_app("testing")
    app.config.from_object(TestConfig)

    with app.app_context():
        # Create database tables
        db.create_all()
        yield app
        # Cleanup after tests
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    """A test client for the app."""
    return app.test_client()


@pytest.fixture
def runner(app):
    """A test runner for the app's CLI commands."""
    return app.test_cli_runner()


@pytest.fixture
def auth_headers(client):
    """Return authentication headers for a regular test user."""
    # Register a user
    client.post("/api/auth/register", json={
        "email": "testuser@example.com",
        "password": "testpass123",
        "first_name": "Test",
        "last_name": "User"
    })

    # Login to get JWT
    response = client.post("/api/auth/login", json={
        "email": "testuser@example.com",
        "password": "testpass123"
    })

    if response.status_code == 200:
        token = response.get_json()["data"]["access_token"]
        return {"Authorization": f"Bearer {token}"}
    return {}


@pytest.fixture
def admin_headers(client):
    """Return authentication headers for an admin test user."""
    from server.models.database import User, UserRole

    with client.application.app_context():
        admin = User(
            email="admin@test.com",
            first_name="Admin",
            last_name="User",
            role=UserRole.ADMIN
        )
        admin.set_password("admin123")
        db.session.add(admin)
        db.session.commit()

    response = client.post("/api/auth/login", json={
        "email": "admin@test.com",
        "password": "admin123"
    })

    if response.status_code == 200:
        token = response.get_json()["data"]["access_token"]
        return {"Authorization": f"Bearer {token}"}
    return {}


@pytest.fixture
def sample_category(client):
    """Create a sample category for testing."""
    from server.models.database import Category

    with client.application.app_context():
        category = Category(
            name="Test Electronics",
            description="Category for testing electronics"
        )
        db.session.add(category)
        db.session.commit()
        return category.id


@pytest.fixture
def sample_product(client, sample_category):
    """Create a sample product for testing."""
    from server.models.database import Product

    with client.application.app_context():
        product = Product(
            name="Test Smartphone",
            description="A sample smartphone for testing",
            price=599.99,
            sku="TEST-PHONE-001",
            stock_quantity=10,
            category_id=sample_category,
        )
        db.session.add(product)
        db.session.commit()
        return product.id
