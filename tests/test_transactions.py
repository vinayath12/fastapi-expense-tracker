
import pytest
from uuid import uuid4


def register_user(client):
    """Register a unique test user and return the user details."""

    unique_id = uuid4().hex[:8]

    user_data = {
        "username": f"testuser_{unique_id}",
        "email": f"test_{unique_id}@example.com",
        "password": "TestPassword123"
    }

    response = client.post("/auth/register", json=user_data)

    assert response.status_code == 201

    return user_data


def login_user(client, user_data):
    """Login and return the JWT access token."""

    response = client.post(
        "/auth/login",
        data={
            "username": user_data["email"],
            "password": user_data["password"]
        }
    )

    assert response.status_code == 200

    return response.json()["access_token"]


@pytest.fixture
def authenticated_client(client):
    """Provide a client authenticated as a test user."""

    user_data = register_user(client)
    token = login_user(client, user_data)

    client.headers.update({
        "Authorization": f"Bearer {token}"
    })

    return client


def transaction_payload(
    amount=500,
    transaction_type="expense",
    description="Test transaction",
    category="Food"
):
    return {
        "amount": amount,
        "type": transaction_type,
        "description": description,
        "transaction_date": "2026-12-18",
        "transaction_category": category
    }


# -------------------------------
# Authentication tests
# -------------------------------

def test_register_user(client):
    user_data = register_user(client)

    assert user_data["username"]


def test_login_user(client):
    user_data = register_user(client)

    response = client.post(
        "/auth/login",
        data={
            "username": user_data["email"],
            "password": user_data["password"]
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


# -------------------------------
# Transaction CRUD tests
# -------------------------------

def test_create_transaction(authenticated_client):
    response = authenticated_client.post(
        "/transactions",
        json=transaction_payload()
    )

    assert response.status_code == 201
    assert response.json()["description"] == "Test transaction"


def test_get_all_transactions(authenticated_client):
    authenticated_client.post(
        "/transactions",
        json=transaction_payload()
    )

    response = authenticated_client.get("/transactions")

    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert len(response.json()["transactions"]) == 1


def test_get_transaction_by_id(authenticated_client):
    create_response = authenticated_client.post(
        "/transactions",
        json=transaction_payload()
    )

    transaction_id = create_response.json()["id"]

    response = authenticated_client.get(
        f"/transactions/{transaction_id}"
    )

    assert response.status_code == 200
    assert response.json()["id"] == transaction_id


def test_get_nonexistent_transaction(authenticated_client):
    response = authenticated_client.get("/transactions/999999")

    assert response.status_code == 404


def test_update_transaction(authenticated_client):
    create_response = authenticated_client.post(
        "/transactions",
        json=transaction_payload()
    )

    transaction_id = create_response.json()["id"]

    updated_data = transaction_payload(
        amount=1000,
        description="Updated transaction",
        category="Shopping"
    )

    response = authenticated_client.put(
        f"/transactions/{transaction_id}",
        json=updated_data
    )

    assert response.status_code == 200
    assert response.json()["description"] == "Updated transaction"


def test_patch_transaction(authenticated_client):
    create_response = authenticated_client.post(
        "/transactions",
        json=transaction_payload()
    )

    transaction_id = create_response.json()["id"]

    response = authenticated_client.patch(
        f"/transactions/{transaction_id}",
        json={"amount": 750}
    )

    assert response.status_code == 200
    assert float(response.json()["amount"]) == 750


def test_delete_transaction(authenticated_client):
    create_response = authenticated_client.post(
        "/transactions",
        json=transaction_payload()
    )

    transaction_id = create_response.json()["id"]

    response = authenticated_client.delete(
        f"/transactions/{transaction_id}"
    )

    assert response.status_code == 200

    get_response = authenticated_client.get(
        f"/transactions/{transaction_id}"
    )

    assert get_response.status_code == 404


# -------------------------------
# Transaction summary test
# -------------------------------

def test_transaction_summary(authenticated_client):
    authenticated_client.post(
        "/transactions",
        json=transaction_payload(
            amount=1000,
            transaction_type="income"
        )
    )

    authenticated_client.post(
        "/transactions",
        json=transaction_payload(
            amount=300,
            transaction_type="expense"
        )
    )

    response = authenticated_client.get("/transactions/summary")

    assert response.status_code == 200
    assert float(response.json()["total_income"]) == 1000
    assert float(response.json()["total_expense"]) == 300
    assert float(response.json()["balance"]) == 700


# -------------------------------
# User authorization test
# -------------------------------

def test_user_cannot_access_another_users_transaction(
    authenticated_client
):
    # User 1 creates a transaction
    create_response = authenticated_client.post(
        "/transactions",
        json=transaction_payload()
    )

    transaction_id = create_response.json()["id"]

    # Register and login as User 2
    second_user = register_user(authenticated_client)
    second_token = login_user(authenticated_client, second_user)

    authenticated_client.headers.update({
        "Authorization": f"Bearer {second_token}"
    })

    # User 2 tries to access User 1's transaction
    response = authenticated_client.get(
        f"/transactions/{transaction_id}"
    )

    assert response.status_code == 404
