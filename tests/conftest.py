import pytest
from app import create_app
from app.extensions import db
from app.models import User, Role

class TestingConfig:
    TESTING = True
    SECRET_KEY = "civic-system-test-secret"
    SQLALCHEMY_DATABASE_URI = "sqlite://"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    WTF_CSRF_ENABLED = False
    RATELIMIT_ENABLED = False
    SESSION_COOKIE_SECURE = False
    REMEMBER_COOKIE_SECURE = False


@pytest.fixture
def app():
    app = create_app(TestingConfig)
    with app.app_context():
        db.create_all()

        yield app

        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def roles(app):
    citizen_role = Role(name="citizen")
    admin_role = Role(name="admin")

    db.session.add_all([citizen_role, admin_role])
    db.session.commit()

    return {
        "citizen": citizen_role,
        "admin": admin_role,
    }


@pytest.fixture
def citizen_user(app, roles):
    user = User(
        first_name="Test",
        last_name="Citizen",
        email="citizen@gmail.com",
        phone_number="0712345678",
        national_id="12345678",
        gender="Male",
    )

    user.set_password("TestPass!123")
    user.roles.append(roles["citizen"])

    db.session.add(user)
    db.session.commit()

    return user


@pytest.fixture
def admin_user(app, roles):
    user = User(
        first_name="Test",
        last_name="Administrator",
        email="admin@gmail.com",
        phone_number="0712345679",
        national_id="12345679",
        gender="Male",
    )

    user.set_password("AdminPass!123")
    user.roles.append(roles["admin"])

    db.session.add(user)
    db.session.commit()

    return user
