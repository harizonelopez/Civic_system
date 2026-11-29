from app.extensions import db
from app.models.notification import Notification

def login_as(client, user):
    with client.session_transaction() as session:
        session["_user_id"] = str(user.id)
        session["_fresh"] = True


def test_citizen_can_view_own_notifications(client, citizen_user):
    notification = Notification(
        user_id=citizen_user.id,
        notification_type="application",
        title="Application Updated",
        message="Your application is now processing.",
        is_read=False,
    )

    db.session.add(notification)
    db.session.commit()

    login_as(client, citizen_user)
    response = client.get("/notifications/")

    assert response.status_code == 200
    assert b"Application Updated" in response.data


def test_citizen_can_mark_notification_as_read(client, citizen_user):
    notification = Notification(
        user_id=citizen_user.id,
        notification_type="application",
        title="Application Updated",
        message="Your application is processing.",
        is_read=False,
    )

    db.session.add(notification)
    db.session.commit()

    login_as(client, citizen_user)

    response = client.post(f"/notifications/{notification.id}/read")
    assert response.status_code == 302

    db.session.refresh(notification)
    assert notification.is_read is True


def test_citizen_can_mark_all_notifications_as_read(client, citizen_user, admin_user):
    own_notification = Notification(
        user_id=citizen_user.id,
        notification_type="application",
        title="Citizen Notification",
        message="Your application was updated.",
        is_read=False,
    )

    other_notification = Notification(
        user_id=admin_user.id,
        notification_type="application",
        title="Admin Notification",
        message="An application was updated.",
        is_read=False,
    )

    db.session.add_all([own_notification, other_notification])
    db.session.commit()

    login_as(client, citizen_user)
    response = client.post("/notifications/mark-all-read")

    assert response.status_code == 302

    db.session.refresh(own_notification)
    db.session.refresh(other_notification)

    assert own_notification.is_read is True
    assert other_notification.is_read is False


def test_citizen_cannot_mark_another_users_notification_as_read(client, citizen_user, admin_user):
    notification = Notification(
        user_id=admin_user.id,
        notification_type="application",
        title="Private Notification",
        message="This belongs to another user.",
        is_read=False,
    )

    db.session.add(notification)
    db.session.commit()

    login_as(client, citizen_user)
    response = client.post(f"/notifications/{notification.id}/read")

    assert response.status_code == 404

    db.session.refresh(notification)
    assert notification.is_read is False

