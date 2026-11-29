def test_anonymous_user_cannot_access_admin(client):
    response = client.get("/admin/dashboard", follow_redirects=False)

    assert response.status_code == 302
    assert response.location.endswith("/auth/login")


def test_citizen_cannot_access_admin(client, citizen_user):
    client.post(
        "/auth/login",
        data={
            "email": citizen_user.email,
            "password": "TestPass!123",
        },
    )
    response = client.get("/admin/dashboard", follow_redirects=False)

    assert response.status_code == 302
    assert response.location == "/"


def test_admin_can_access_dashboard(client, admin_user):
    client.post(
        "/auth/login",
        data={
            "email": admin_user.email,
            "password": "AdminPass!123",
        },
    )
    response = client.get("/admin/dashboard")

    assert response.status_code == 200
