import pytest
from app.extensions import db
from app.models import (
    ServiceRequest,
    Department,
    Service,
    ServiceOption,
    ServiceCategory,
)
from app.models.notification import Notification

@pytest.fixture
def application(app, citizen_user):
    application = ServiceRequest(
        title="Business Permit - New Permit",
        description="Test application",
        service_slug="business-permits",
        option_code="new-permit",
        form_data={},
        service_snapshot={},
        citizen_id=citizen_user.id,
    )

    db.session.add(application)
    db.session.commit()

    return application


def test_citizen_can_view_own_application(client, citizen_user, application):
    client.post("/auth/login",
        data={
            "email": citizen_user.email,
            "password": "TestPass!123",
        },
    )

    response = client.get(f"/requests/track/{application.reference_number}")
    assert response.status_code == 200


def test_citizen_cannot_view_another_citizens_application(client, roles, application):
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

    client.post("/auth/login",
        data={
            "email": another_citizen.email,
            "password": "AnotherPass!123",
        },
    )

    response = client.get(f"/requests/track/{application.reference_number}", follow_redirects=False)

    assert response.status_code == 302
    assert "/requests/track" in response.location


@pytest.fixture
def business_service(app):
    department = Department(name="Business Services", code="BUS")

    db.session.add(department)
    db.session.flush()

    service = Service(
        name="Business Permits",
        code="business-permits",
        description="Business permit services",
        department_id=department.id,
        is_active=True
    )

    db.session.add(service)
    db.session.flush()

    option = ServiceOption(
        name="New Business Permit",
        code="new-permit",
        description="Apply for a new business permit",
        service_id=service.id,
        fee=500,
        processing_days=5,
        is_active=True
    )

    db.session.add(option)
    db.session.commit()

    return service


def test_citizen_can_submit_business_application(client, citizen_user, business_service):
    client.post("/auth/login",
        data={
            "email": citizen_user.email,
            "password": "TestPass!123",
        },
    )

    response = client.post("/requests/featured/business-permits/apply/new-permit",
        data={
            "business_name": "Bright Future Enterprises",
            "business_type": "sole_proprietorship",
            "business_activity": "Retail business services",
            "business_location": "Muranga Town",
            "ward": "Town Ward",
            "postal_address": "P.O. Box 123",
            "additional_information": "New business registration",
        },
        follow_redirects=False,
    )

    assert response.status_code == 302

    application = ServiceRequest.query.filter_by(
        citizen_id=citizen_user.id,
        service_slug="business-permits",
        option_code="new-permit"
    ).first()

    assert application is not None
    assert application.reference_number.startswith("CSR-")
    assert application.service_id == business_service.id
    assert application.form_data["business_name"] == "Bright Future Enterprises"
    assert application.form_data["national_id"] == citizen_user.national_id
    assert application.service_snapshot["service"]["name"] == "Business Permits"
    assert application.service_snapshot["option"]["name"] == "New Business Permit"


def test_admin_can_update_application_status(client, admin_user, application):
    client.post("/auth/login",
        data={
            "email": admin_user.email,
            "password": "AdminPass!123",
        },
    )

    response = client.post(f"/admin/applications/{application.id}/update-status",
        data={
            "status": "approved",
            "return_from": "applications",
        },
        follow_redirects=False,
    )

    assert response.status_code == 302
    assert f"/admin/applications/{application.id}" in response.location

    updated_application = db.session.get(ServiceRequest, application.id)
    assert updated_application.status == "approved"


def test_status_update_creates_citizen_notification(client, admin_user, application, citizen_user):
    client.post("/auth/login",
        data={
            "email": admin_user.email,
            "password": "AdminPass!123",
        },
    )

    client.post(f"/admin/applications/{application.id}/update-status",
        data={
            "status": "approved",
            "return_from": "applications",
        },
    )

    notification = Notification.query.filter_by(user_id=citizen_user.id, notification_type="application").first()

    assert notification is not None
    assert notification.title == "Application Status Updated"
    assert "Approved" in notification.message
    assert notification.is_read is False
    assert application.reference_number in notification.link


def test_admin_cannot_set_invalid_application_status(client, admin_user, application):
    client.post("/auth/login",
        data={
            "email": admin_user.email,
            "password": "AdminPass!123",
        },
    )

    original_status = application.status
    response = client.post(f"/admin/applications/{application.id}/update-status",
        data={
            "status": "invalid_status",
            "return_from": "applications",
        },
        follow_redirects=False,
    )

    assert response.status_code == 302

    updated_application = db.session.get(ServiceRequest, application.id)

    assert updated_application.status == original_status
    assert Notification.query.count() == 0


@pytest.fixture
def application_filter_data(app, citizen_user):
    department = Department(name="Test Department", code="TEST")
    category_one = ServiceCategory(name="Business Services")
    category_two = ServiceCategory(name="Building Services")

    db.session.add_all([
        department,
        category_one,
        category_two
    ])
    db.session.flush()

    service_one = Service(
        name="Business Permits",
        code="business-permits",
        description="Business permit services",
        department_id=department.id,
        category_id=category_one.id
    )

    service_two = Service(
        name="Building Plan Approval",
        code="building-plan-approval",
        description="Building approval services",
        department_id=department.id,
        category_id=category_two.id
    )

    db.session.add_all([service_one, service_two])
    db.session.flush()

    option_one = ServiceOption(
        name="New Business Permit",
        code="new-permit",
        description="New permit application",
        service_id=service_one.id
    )

    option_two = ServiceOption(
        name="New Building Plan",
        code="new-plan",
        description="New building plan application",
        service_id=service_two.id
    )

    db.session.add_all([option_one, option_two])
    db.session.flush()

    application_one = ServiceRequest(
        title="Business Permit Application",
        description="Business application",
        citizen_id=citizen_user.id,
        service_id=service_one.id,
        service_option_id=option_one.id,
        status="approved"
    )

    application_two = ServiceRequest(
        title="Building Plan Application",
        description="Building application",
        citizen_id=citizen_user.id,
        service_id=service_two.id,
        service_option_id=option_two.id,
        status="submitted"
    )

    db.session.add_all([application_one, application_two])
    db.session.commit()

    return {
        "category": category_one,
        "service": service_one,
        "option": option_one,
        "business_application": application_one,
        "building_application": application_two,
    }


def test_admin_can_filter_applications_by_category(client, admin_user, application_filter_data):
    client.post("/auth/login",
        data={
            "email": admin_user.email,
            "password": "AdminPass!123",
        },
    )

    data = application_filter_data
    response = client.get(f"/admin/applications?category_id={data['category'].id}")

    assert response.status_code == 200
    assert data["business_application"].reference_number.encode() in response.data
    assert data["building_application"].reference_number.encode() not in response.data


def test_admin_can_filter_applications_by_service(client, admin_user, application_filter_data):
    client.post("/auth/login",
        data={
            "email": admin_user.email,
            "password": "AdminPass!123",
        },
    )

    data = application_filter_data
    response = client.get(f"/admin/applications?service_id={data['service'].id}")

    assert response.status_code == 200
    assert data["business_application"].reference_number.encode() in response.data
    assert data["building_application"].reference_number.encode() not in response.data


def test_admin_can_filter_applications_by_service_option(client, admin_user, application_filter_data):
    client.post("/auth/login",
        data={
            "email": admin_user.email,
            "password": "AdminPass!123",
        },
    )

    data = application_filter_data
    response = client.get(f"/admin/applications?option_id={data['option'].id}")

    assert response.status_code == 200
    assert data["business_application"].reference_number.encode() in response.data
    assert data["building_application"].reference_number.encode() not in response.data


def test_admin_can_filter_applications_by_status(client, admin_user, application_filter_data):
    client.post("/auth/login",
        data={
            "email": admin_user.email,
            "password": "AdminPass!123",
        },
    )

    data = application_filter_data
    response = client.get("/admin/applications?status=approved")

    assert response.status_code == 200
    assert data["business_application"].reference_number.encode() in response.data
    assert data["building_application"].reference_number.encode() not in response.data

