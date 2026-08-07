def test_list_applications_requires_login(client):
    """Anonymous requests to the API should be rejected with 401."""
    response = client.get("/api/applications")

    assert response.status_code == 401

def test_list_applications_returns_empty_for_new_user(auth_client):
    """A user with no application gets an empty list, not an error."""
    response = auth_client.get("/api/applications")

    assert response.status_code == 200
    assert response.get_json() == []

def test_create_application(auth_client):
    """POSTing valid data creates an application and returns 201."""
    response = auth_client.post("/api/applications", json={
        "company": "Stripe",
        "job_title": "Backend Engineer",
        "date_applied": "2026-08-01",
        "status": "Applied"
    })

    assert response.status_code == 201

    data = response.get_json()
    assert data["company"] == "Stripe"
    assert data["id"] is not None

def test_create_application_rejects_invalid_status(auth_client):
    """An unrecognized status should be rejected with 400, not saved."""
    response = auth_client.post("/api/applications", json={
        "company": "Stripe",
        "job_title": "Backend Engineer",
        "date_applied": "2026-08-01",
        "status": "Offerd"
    })

    assert response.status_code == 400
    assert "status" in response.get_json()["error"]

def test_create_application_rejects_missing_company(auth_client):
    """A missing required field should be rejected with 400, not saved"""
    response = auth_client.post("/api/applications", json={
        "job_title": "Backend Engineer",
        "date_applied": "2026-08-01",
        "status": "Applied"
    })

    assert response.status_code == 400

def test_get_nonexistent_application_returns_404(auth_client):
    """A nonexistent application should be rejected with 404"""
    response = auth_client.get("/api/applications/999")
    assert response.status_code == 404
    assert response.get_json()["error"] == "Application not found"

def test_user_cannot_see_another_users_applications(auth_client, other_client):
    """Applications created by one user must not be visible to another."""
    # The second user creates an application
    response = other_client.post("/api/applications", json={
        "company": "Stripe",
        "job_title": "Backend Engineer",
        "date_applied": "2026-08-01",
        "status": "Applied"
    })
    assert response.status_code == 201
    other_id = response.get_json()["id"]

    # The first user's list should not include it
    response = auth_client.get("/api/applications")
    assert response.status_code == 200
    assert response.get_json() == []

    # And fetching it directly should look like it doesn't exist
    response = auth_client.get(f"/api/applications/{other_id}")
    assert response.status_code == 404

def test_PUT_updates_application(auth_client):
    """A PUT updates the record and the change persists."""
    response = auth_client.post("/api/applications", json={
        "company": "Stripe",
        "job_title": "Backend Engineer",
        "date_applied": "2026-08-01",
        "status": "Applied"
    })
    applications_id = response.get_json()["id"]

    response = auth_client.put(f"/api/applications/{applications_id}", json={
        "company": "Stripe",
        "job_title": "Senior Backend Engineer",
        "date_applied": "2026-08-01",
        "status": "Interviewing"
    })
    assert response.status_code == 200

    response = auth_client.get(f"/api/applications/{applications_id}")
    data = response.get_json()

    assert data["job_title"] == "Senior Backend Engineer"
    assert data["status"] == "Interviewing"

def test_delete_application(auth_client):
    """Deleting an application returns 204 and the record is gone."""
    response = auth_client.post("/api/applications", json={
        "company": "Stripe",
        "job_title": "Backend Engineer",
        "date_applied": "2026-08-01",
        "status": "Applied"
    })
    assert response.status_code == 201
    application_id = response.get_json()["id"]

    response = auth_client.delete(f"/api/applications/{application_id}")
    assert response.status_code == 204

    # Verify it's actually gone, not just reported as deleted
    response = auth_client.get(f"/api/applications/{application_id}")
    assert response.status_code == 404

def test_create_applications_rejects_invalid_dates(auth_client):
    """An invalid date should be rejected with 400, not saved"""
    response = auth_client.post("/api/applications", json={
        "company": "Stripe",
        "job_title": "Backend Engineer",
        "date_applied": "not-a-date",
        "status": "Applied"
    })

    assert response.status_code == 400
    assert "date_applied" in response.get_json()["error"]

def test_user_cannot_update_another_users_application(auth_client, other_client):
    """A user must not be able to modify another user's application."""
    # Second user creates an application
    response = other_client.post("/api/applications", json={
        "company": "Stripe",
        "job_title": "Backend Engineer",
        "date_applied": "2026-08-01",
        "status": "Applied"
    })
    assert response.status_code == 201
    other_id = response.get_json()["id"]

    # Attempting to update it directly should look like it doesn't exist
    response = auth_client.put(f"/api/applications/{other_id}", json={
        "company": "Hacked",
        "job_title": "Backend Engineer",
        "date_applied": "2026-08-01",
        "status": "Offer"
    })
    assert response.status_code == 404