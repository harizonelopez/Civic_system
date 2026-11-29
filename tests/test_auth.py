from app.extensions import db
from app.models import User

def test_register_page_loads(client):
    response = client.get("/auth/register")

    assert response.status_code == 200


def test_citizen_can_register(client, roles):
    response = client.post(
        "/auth/register",
        data={
            "first_name": "New",
            "last_name": "Citizen",
            "email": "newcitizen@gmail.com",
            "phone_number": "0712345670",
            "national_id": "12345670",
            "gender": "Male",
            "password": "StrongPass!123",
            "confirm_password": "StrongPass!123",
        },
        follow_redirects=False,
    )
    assert response.status_code == 302

    user = User.query.filter_by(email="newcitizen@gmail.com").first()

    assert user is not None
    assert user.has_role("citizen")
    assert user.check_password("StrongPass!123")


def test_citizen_can_login(client, citizen_user):
    response = client.post(
        "/auth/login",
        data={
            "email": citizen_user.email,
            "password": "TestPass!123",
        },
        follow_redirects=False,
    )

    assert response.status_code == 302
    with client.session_transaction() as session:
        assert "_user_id" in session

    user = db.session.get(User, citizen_user.id)
    assert user.last_login_at is not None


def test_login_rejects_wrong_password(client, citizen_user):
    response = client.post(
        "/auth/login",
        data={
            "email": citizen_user.email,
            "password": "WrongPassword!123",
        },
    )

    assert response.status_code == 200
    with client.session_transaction() as session:
        assert "_user_id" not in session


def test_logout(client, citizen_user):
    client.post(
        "/auth/login",
        data={
            "email": citizen_user.email,
            "password": "TestPass!123",
        },
    )
    response = client.post("/auth/logout", follow_redirects=False)

    assert response.status_code == 302
    with client.session_transaction() as session:
        assert "_user_id" not in session


def test_forgot_password_page_loads(client):
    response = client.get("/auth/forgot-password")

    assert response.status_code == 200


def test_password_reset_verification(client, citizen_user):
    response = client.post(
        "/auth/forgot-password",
        data={
            "email": citizen_user.email,
            "national_id": citizen_user.national_id,
        },
        follow_redirects=False,
    )

    assert response.status_code == 302
    with client.session_transaction() as session:
        assert session.get("password_reset_user_id") == citizen_user.id


def test_password_reset_rejects_wrong_identity(client, citizen_user):
    response = client.post(
        "/auth/forgot-password",
        data={
            "email": citizen_user.email,
            "national_id": "87654321",
        },
        follow_redirects=False,
    )

    assert response.status_code == 200
    with client.session_transaction() as session:
        assert "password_reset_user_id" not in session

