from app.extensions import db
from app.models import User

def login_as(client, email, password):
    return client.post("/auth/login",
        data={
            "email": email,
            "password": password,
        },
        follow_redirects=True,
    )


def test_admin_can_view_citizens(client, admin_user, citizen_user):
    login_as(client, "admin@gmail.com", "AdminPass!123")
    response = client.get("/admin/citizens")

    assert response.status_code == 200
    assert b"citizen@gmail.com" in response.data


def test_admin_can_view_citizen_details(client, admin_user, citizen_user):
    login_as(client, "admin@gmail.com", "AdminPass!123")
    response = client.get(f"/admin/citizens/{citizen_user.id}")

    assert response.status_code == 200
    assert b"citizen@gmail.com" in response.data


def test_admin_can_open_edit_citizen_page(client, admin_user, citizen_user):
    login_as(client, "admin@gmail.com", "AdminPass!123")
    response = client.get(f"/admin/citizens/{citizen_user.id}/edit")

    assert response.status_code == 200


def test_admin_can_update_citizen_details(client, app, admin_user, citizen_user):
    login_as(client, "admin@gmail.com", "AdminPass!123")
    response = client.post(f"/admin/citizens/{citizen_user.id}/edit",
        data={
            "first_name": "Updated",
            "last_name": "Citizen",
            "email": "updated@gmail.com",
            "phone_number": "0712345680",
            "national_id": "12345670",
            "gender": "Female",
            "submit": "Update",
        },
        follow_redirects=True,
    )

    assert response.status_code == 200
    with app.app_context():
        updated = db.session.get(User, citizen_user.id)

        assert updated.first_name == "Updated"
        assert updated.email == "updated@gmail.com"
        assert updated.phone_number == "0712345680"
        assert updated.national_id == "12345670"
        assert updated.gender == "Female"


def test_admin_can_delete_citizen_account(client, app, admin_user, citizen_user):
    login_as(client, "admin@gmail.com", "AdminPass!123")
    response = client.post(f"/admin/citizens/{citizen_user.id}/delete", follow_redirects=True)

    assert response.status_code == 200
    with app.app_context():
        deleted = db.session.get(User, citizen_user.id)

        assert deleted is not None
        assert deleted.first_name == "Deleted"
        assert deleted.last_name == "Citizen"
        assert deleted.email.endswith("@deleted.invalid")
        assert deleted.phone_number is None
        assert deleted.national_id is None
        assert deleted.gender is None
        assert deleted.is_active is False
        assert deleted.is_verified is False


def test_admin_can_toggle_citizen_status(client, app, admin_user, citizen_user):
    login_as(client, "admin@gmail.com", "AdminPass!123")
    response = client.post(f"/admin/citizens/{citizen_user.id}/toggle-status", follow_redirects=True)

    assert response.status_code == 200
    with app.app_context():
        citizen = db.session.get(User, citizen_user.id)
        assert citizen.is_active is False


def test_citizen_cannot_access_admin_citizen_management(client, citizen_user):
    login_as(client, "citizen@gmail.com", "TestPass!123")
    response = client.get("/admin/citizens")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")


def test_anonymous_user_cannot_access_citizen_management(client):
    response = client.get("/admin/citizens")

    assert response.status_code == 302
    assert "/auth/login" in response.headers["Location"]
