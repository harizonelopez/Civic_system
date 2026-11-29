from app.extensions import db
from app.models import User

def login_citizen(client, citizen_user):
    return client.post("/auth/login",
        data={
            "email": citizen_user.email,
            "password": "TestPass!123",
        },
    )


def test_citizen_can_view_edit_profile(client, citizen_user):
    login_citizen(client, citizen_user)

    response = client.get("/edit-profile")
    assert response.status_code == 200


def test_citizen_can_update_profile(client, citizen_user):
    login_citizen(client, citizen_user)

    response = client.post("/edit-profile",
        data={
            "first_name": "Updated",
            "last_name": "Citizen",
            "phone_number": "0712345681",
            "national_id": "12345681",
            "gender": "Female",
            "submit": "Save Changes",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200

    user = db.session.get(User, citizen_user.id)

    assert user.first_name == "Updated"
    assert user.last_name == "Citizen"
    assert user.phone_number == "0712345681"
    assert user.national_id == "12345681"
    assert user.gender == "Female"


def test_profile_rejects_duplicate_national_id(client, citizen_user, admin_user):
    login_citizen(client, citizen_user)

    response = client.post("/edit-profile",
        data={
            "first_name": "Test",
            "last_name": "Citizen",
            "phone_number": citizen_user.phone_number,
            "national_id": admin_user.national_id,
            "gender": "Male",
            "submit": "Save Changes",
        },
    )
    assert response.status_code == 200

    user = db.session.get(User, citizen_user.id)
    assert user.national_id != admin_user.national_id


def test_profile_rejects_duplicate_phone_number(client, citizen_user, admin_user):
    login_citizen(client, citizen_user)

    response = client.post("/edit-profile",
        data={
            "first_name": "Test",
            "last_name": "Citizen",
            "phone_number": admin_user.phone_number,
            "national_id": citizen_user.national_id,
            "gender": "Male",
            "submit": "Save Changes",
        },
    )
    assert response.status_code == 200

    user = db.session.get(User, citizen_user.id)
    assert user.phone_number != admin_user.phone_number


def test_citizen_can_change_password(client, citizen_user):
    login_citizen(client, citizen_user)

    response = client.post("/edit-profile",
        data={
            "current_password": "TestPass!123",
            "new_password": "NewPass!456",
            "confirm_password": "NewPass!456",
            "change_password": "Update Password",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200

    user = db.session.get(User, citizen_user.id)
    assert user.check_password("NewPass!456")


def test_password_change_rejects_wrong_current_password(client, citizen_user):
    login_citizen(client, citizen_user)

    response = client.post("/edit-profile",
        data={
            "current_password": "WrongPass!123",
            "new_password": "NewPass!456",
            "confirm_password": "NewPass!456",
            "change_password": "Update Password",
        },
    )
    assert response.status_code == 200

    user = db.session.get(User, citizen_user.id)
    assert user.check_password("TestPass!123")


def test_password_change_rejects_same_password(client, citizen_user):
    login_citizen(client, citizen_user)

    response = client.post("/edit-profile",
        data={
            "current_password": "TestPass!123",
            "new_password": "TestPass!123",
            "confirm_password": "TestPass!123",
            "change_password": "Update Password",
        },
    )
    assert response.status_code == 200

    user = db.session.get(User, citizen_user.id)
    assert user.check_password("TestPass!123")


def test_anonymous_user_cannot_access_edit_profile(client):
    response = client.get("/edit-profile")

    assert response.status_code == 302
    assert "/auth/login" in response.location

