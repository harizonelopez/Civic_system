from app.extensions import db
from app.models.support_request import SupportRequest
from app.models.notification import Notification

def support_form_data(**overrides):
    data = {
        "full_name": "Test Citizen",
        "email": "citizen@gmail.com",
        "category": "application",
        "subject": "Help with my application",
        "application_reference": "",
        "message": (
            "I need assistance with my application because "
            "I cannot track its current status."
        ),
    }
    data.update(overrides)
    return data


def test_citizen_can_submit_support_request(client, citizen_user):
    with client:
        client.post("/auth/login",
            data={
                "email": "citizen@gmail.com",
                "password": "TestPass!123",
            },
            follow_redirects=True,
        )

        response = client.post("/support/contact",
            data=support_form_data(),
            follow_redirects=True,
        )

        assert response.status_code == 200

        support_request = SupportRequest.query.first()

        assert support_request is not None
        assert support_request.citizen_id == citizen_user.id
        assert support_request.email == citizen_user.email
        assert support_request.category == "application"
        assert support_request.reference_number.startswith("SUP-")


def test_guest_can_submit_support_request(client):
    response = client.post("/support/contact",
        data=support_form_data(
            full_name="Guest User",
            email="guest@gmail.com",
        ),
        follow_redirects=True,
    )

    assert response.status_code == 200

    support_request = SupportRequest.query.first()

    assert support_request is not None
    assert support_request.citizen_id is None
    assert support_request.full_name == "Guest User"
    assert support_request.email == "guest@gmail.com"


def test_citizen_can_view_own_support_requests(client, citizen_user):
    support_request = SupportRequest(
        citizen_id=citizen_user.id,
        full_name=citizen_user.full_name,
        email=citizen_user.email,
        category="application",
        subject="Application assistance",
        message="I need help tracking my application status.",
    )

    db.session.add(support_request)
    db.session.commit()

    with client:
        client.post("/auth/login",
            data={
                "email": "citizen@gmail.com",
                "password": "TestPass!123",
            },
        )

        response = client.get("/support/my-requests")

        assert response.status_code == 200
        assert support_request.reference_number.encode() in response.data


def test_citizen_cannot_view_another_citizens_support_request(client, citizen_user, app, roles):
    from app.models import User

    another_citizen = User(
        first_name="Another",
        last_name="Citizen",
        email="another@gmail.com",
        phone_number="0712345680",
        national_id="12345680",
        gender="Male",
    )
    another_citizen.set_password("AnotherPass!123")
    another_citizen.roles.append(roles["citizen"])

    db.session.add(another_citizen)
    db.session.commit()

    support_request = SupportRequest(
        citizen_id=another_citizen.id,
        full_name=another_citizen.full_name,
        email=another_citizen.email,
        category="account",
        subject="Account assistance",
        message="I need help accessing my account.",
    )

    db.session.add(support_request)
    db.session.commit()

    with client:
        client.post("/auth/login",
            data={
                "email": "citizen@gmail.com",
                "password": "TestPass!123",
            },
        )
        response = client.get(f"/support/my-requests/{support_request.id}")

        assert response.status_code == 404


def test_citizen_can_view_own_support_request_details(client, citizen_user):
    support_request = SupportRequest(
        citizen_id=citizen_user.id,
        full_name=citizen_user.full_name,
        email=citizen_user.email,
        category="technical",
        subject="Technical assistance",
        message="I need help resolving a technical issue.",
    )

    db.session.add(support_request)
    db.session.commit()

    with client:
        client.post("/auth/login",
            data={
                "email": "citizen@gmail.com",
                "password": "TestPass!123",
            },
        )
        response = client.get(f"/support/my-requests/{support_request.id}")

        assert response.status_code == 200
        assert support_request.reference_number.encode() in response.data


def test_anonymous_user_cannot_view_support_requests(client):
    response = client.get("/support/my-requests")

    assert response.status_code == 302
    assert "/login" in response.location



def test_admin_can_view_all_support_requests(client, admin_user, citizen_user):
    support_request = SupportRequest(
        citizen_id=citizen_user.id,
        full_name=citizen_user.full_name,
        email=citizen_user.email,
        category="application",
        subject="Application assistance",
        message="I need help tracking my application.",
    )
    db.session.add(support_request)
    db.session.commit()

    client.post("/auth/login",
        data={
            "email": admin_user.email,
            "password": "AdminPass!123",
        },
    )

    response = client.get("/admin/support-requests")

    assert response.status_code == 200
    assert support_request.reference_number.encode() in response.data


def test_admin_can_view_support_request_details(client, admin_user, citizen_user):
    support_request = SupportRequest(
        citizen_id=citizen_user.id,
        full_name=citizen_user.full_name,
        email=citizen_user.email,
        category="technical",
        subject="Technical assistance",
        message="I need help resolving a technical problem.",
    )
    db.session.add(support_request)
    db.session.commit()

    client.post("/auth/login",
        data={
            "email": admin_user.email,
            "password": "AdminPass!123",
        },
    )
    response = client.get(f"/admin/support-requests/{support_request.id}")

    assert response.status_code == 200
    assert support_request.reference_number.encode() in response.data


def test_admin_can_update_support_request(client, admin_user, citizen_user):
    support_request = SupportRequest(
        citizen_id=citizen_user.id,
        full_name=citizen_user.full_name,
        email=citizen_user.email,
        category="account",
        subject="Account assistance",
        message="I need help accessing my account.",
    )
    db.session.add(support_request)
    db.session.commit()

    client.post("/auth/login",
        data={
            "email": admin_user.email,
            "password": "AdminPass!123",
        },
    )

    response = client.post(f"/admin/support-requests/{support_request.id}",
        data={
            "status": "resolved",
            "admin_response": "Your issue has been resolved.",
        },
        follow_redirects=True,
    )

    assert response.status_code == 200
    updated_request = db.session.get(SupportRequest, support_request.id)

    assert updated_request.status == "resolved"
    assert updated_request.admin_response == "Your issue has been resolved."
    assert updated_request.resolved_at is not None


def test_citizen_cannot_access_admin_support_requests(client, citizen_user):
    client.post("/auth/login",
        data={
            "email": citizen_user.email,
            "password": "TestPass!123",
        },
    )
    response = client.get("/admin/support-requests")

    assert response.status_code == 302
    assert response.location.endswith("/")


def test_admin_support_update_creates_citizen_notification(client, admin_user, citizen_user):
    support_request = SupportRequest(
        citizen_id=citizen_user.id,
        full_name=citizen_user.full_name,
        email=citizen_user.email,
        category="application",
        subject="Application assistance",
        message="I need help tracking my application.",
    )

    db.session.add(support_request)
    db.session.commit()

    client.post("/auth/login",
        data={
            "email": admin_user.email,
            "password": "AdminPass!123",
        },
    )

    client.post(f"/admin/support-requests/{support_request.id}",
        data={
            "status": "in_progress",
            "admin_response": "We are reviewing your request.",
        },
    )

    notification = Notification.query.filter_by(
        user_id=citizen_user.id,
        notification_type="support",
        title="Support Request Updated",
    ).first()

    assert notification is not None
    assert "In Progress" in notification.message
    assert "We are reviewing your request." in notification.message
    assert notification.is_read is False

