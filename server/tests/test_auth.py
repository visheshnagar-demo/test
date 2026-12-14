from server.services.auth import get_password_hash, verify_password


def test_password_hashing_and_verification():
    """Verify that bcrypt password hashing is secure, non-plaintext, and verifiable."""
    raw_password = "mySecretPassword123"
    hashed = get_password_hash(raw_password)

    assert hashed != raw_password
    assert hashed.startswith("$2b$") or hashed.startswith("$2a$")
    assert verify_password(raw_password, hashed) is True
    assert verify_password("wrongPassword", hashed) is False


def test_health_check_endpoint(client):
    """Test health check endpoint."""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_login_doctor_success_with_role(client):
    """Test doctor can log in specifying role='doctor'."""
    payload = {
        "email": "doctor@hospital.com",
        "password": "doctorpassword",
        "role": "doctor",
    }
    response = client.post("/api/v1/auth/login", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert data["expires_in"] > 0
    assert data["user"]["email"] == "doctor@hospital.com"
    assert data["user"]["role"] == "doctor"
    assert data["user"]["name"] == "Dr. Sarah Johnson"


def test_login_patient_success_with_role(client):
    """Test patient can log in specifying role='patient'."""
    payload = {
        "email": "test@example.com",
        "password": "testpassword",
        "role": "patient",
    }
    response = client.post("/api/v1/auth/login", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["user"]["email"] == "test@example.com"
    assert data["user"]["role"] == "patient"


def test_login_unified_without_role(client):
    """Test unified login without specifying role works for any valid user."""
    payload = {
        "email": "doctor@hospital.com",
        "password": "doctorpassword",
    }
    response = client.post("/api/v1/auth/login", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["user"]["role"] == "doctor"


def test_login_role_mismatch_returns_401(client):
    """Test that selecting role 'doctor' with patient credentials returns 401 Unauthorized."""
    payload = {
        "email": "test@example.com",  # Patient email
        "password": "testpassword",
        "role": "doctor",  # Trying to authenticate as doctor
    }
    response = client.post("/api/v1/auth/login", json=payload)
    assert response.status_code == 401
    assert "role mismatch" in response.json()["detail"].lower()


def test_login_invalid_password_returns_401(client):
    """Test login with wrong password returns 401."""
    payload = {
        "email": "doctor@hospital.com",
        "password": "wrongpassword123",
    }
    response = client.post("/api/v1/auth/login", json=payload)
    assert response.status_code == 401
    assert "invalid email or password" in response.json()["detail"].lower()


def test_login_nonexistent_user_returns_401(client):
    """Test login with unknown email returns 401."""
    payload = {
        "email": "nonexistent@hospital.com",
        "password": "anyPassword123",
    }
    response = client.post("/api/v1/auth/login", json=payload)
    assert response.status_code == 401


def test_login_missing_required_fields_returns_422(client):
    """Test submitting incomplete payload returns 422 Unprocessable Entity."""
    response = client.post(
        "/api/v1/auth/login", json={"email": "incomplete@hospital.com"}
    )
    assert response.status_code == 422


def test_register_new_patient_success(client):
    """Test registering a new patient."""
    payload = {
        "email": "new.patient@example.com",
        "password": "securepassword123",
        "name": "Jane Doe",
        "role": "patient",
        "phone": "555-0999",
    }
    response = client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "new.patient@example.com"
    assert data["name"] == "Jane Doe"
    assert data["role"] == "patient"
    assert "hashed_password" not in data

    # Verify newly registered patient can log in
    login_res = client.post(
        "/api/v1/auth/login",
        json={
            "email": "new.patient@example.com",
            "password": "securepassword123",
            "role": "patient",
        },
    )
    assert login_res.status_code == 200


def test_register_duplicate_email_returns_400(client):
    """Test registering with an existing email returns 400 Bad Request."""
    payload = {
        "email": "test@example.com",
        "password": "password123",
        "name": "Duplicate User",
        "role": "patient",
    }
    response = client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 400
    assert "already exists" in response.json()["detail"].lower()


def test_get_current_user_me_success(client, doctor_headers):
    """Test /api/v1/auth/me returns current user info when valid JWT is provided."""
    response = client.get("/api/v1/auth/me", headers=doctor_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "doctor@hospital.com"
    assert data["role"] == "doctor"


def test_get_current_user_me_unauthorized_without_token(client):
    """Test /api/v1/auth/me returns 401 when no token is provided."""
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401


def test_get_current_user_me_invalid_token(client):
    """Test /api/v1/auth/me returns 401 with tampered/invalid token."""
    response = client.get(
        "/api/v1/auth/me", headers={"Authorization": "Bearer invalid.token.value"}
    )
    assert response.status_code == 401


def test_logout_endpoint(client, patient_headers):
    """Test logout endpoint returns success message."""
    response = client.post("/api/v1/auth/logout", headers=patient_headers)
    assert response.status_code == 200
    assert "logged out successfully" in response.json()["detail"].lower()
