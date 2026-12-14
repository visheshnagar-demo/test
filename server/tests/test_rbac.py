def test_doctor_can_access_doctor_dashboard(client, doctor_headers):
    """Verify that an authenticated doctor can access the doctor dashboard."""
    response = client.get("/api/v1/doctor/dashboard", headers=doctor_headers)
    assert response.status_code == 200
    data = response.json()
    assert "metrics" in data
    assert data["doctor"]["role"] == "doctor"


def test_doctor_can_list_patients(client, doctor_headers):
    """Verify that doctor can list registered patients."""
    response = client.get("/api/v1/doctor/patients", headers=doctor_headers)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_patient_cannot_access_doctor_dashboard(client, patient_headers):
    """Verify that a patient receives 403 Forbidden when trying to access doctor dashboard."""
    response = client.get("/api/v1/doctor/dashboard", headers=patient_headers)
    assert response.status_code == 403
    assert (
        "forbidden" in response.json()["detail"].lower()
        or "lacks permission" in response.json()["detail"].lower()
    )


def test_patient_can_access_patient_dashboard(client, patient_headers):
    """Verify that an authenticated patient can access the patient dashboard."""
    response = client.get("/api/v1/patient/dashboard", headers=patient_headers)
    assert response.status_code == 200
    data = response.json()
    assert "summary" in data
    assert data["patient"]["role"] == "patient"


def test_patient_can_access_medical_records(client, patient_headers):
    """Verify that an authenticated patient can view their medical records."""
    response = client.get("/api/v1/patient/records", headers=patient_headers)
    assert response.status_code == 200
    data = response.json()
    assert "medical_history" in data


def test_doctor_cannot_access_patient_dashboard(client, doctor_headers):
    """Verify that a doctor receives 403 Forbidden when trying to access patient dashboard."""
    response = client.get("/api/v1/patient/dashboard", headers=doctor_headers)
    assert response.status_code == 403


def test_admin_can_access_both_doctor_and_patient_dashboards(client, admin_headers):
    """Verify that an admin has superuser access across doctor and patient portals."""
    doc_res = client.get("/api/v1/doctor/dashboard", headers=admin_headers)
    assert doc_res.status_code == 200

    pat_res = client.get("/api/v1/patient/dashboard", headers=admin_headers)
    assert pat_res.status_code == 200


def test_unauthenticated_requests_return_401(client):
    """Verify that unauthenticated requests to protected endpoints return 401."""
    doc_res = client.get("/api/v1/doctor/dashboard")
    assert doc_res.status_code == 401

    pat_res = client.get("/api/v1/patient/dashboard")
    assert pat_res.status_code == 401
