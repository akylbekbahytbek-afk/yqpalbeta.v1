#!/usr/bin/env python3
"""
Quick role workflow verification script for current RBAC architecture.

Public self-registration is disabled.
Provisioning chain:
- ADMIN creates DIRECTOR
- DIRECTOR creates DOCTOR
"""

import requests
from typing import Dict

BASE_URL = "http://localhost:8000/api/v1"


class TestClient:
    def __init__(self, base_url: str = BASE_URL):
        self.base_url = base_url
        self.token = None
        self.user_role = None

    def attempt_public_register(self, email: str, username: str, password: str, full_name: str = None) -> Dict:
        """Public registration should return 403."""
        response = requests.post(
            f"{self.base_url}/auth/register",
            json={
                "email": email,
                "username": username,
                "password": password,
                "full_name": full_name or username,
            },
            timeout=15,
        )
        return {"status": response.status_code, "data": response.json()}

    def login(self, email: str, password: str) -> bool:
        response = requests.post(
            f"{self.base_url}/auth/login",
            json={"email": email, "password": password},
            timeout=15,
        )
        if response.status_code == 200:
            data = response.json()
            self.token = data["access_token"]
            self.user_role = data["user"].get("role")
            return True
        return False

    def get_headers(self) -> Dict:
        return {"Authorization": f"Bearer {self.token}"} if self.token else {}

    def create_doctor(self, email: str, username: str, password: str, full_name: str = None) -> Dict:
        response = requests.post(
            f"{self.base_url}/directors/doctors",
            headers=self.get_headers(),
            json={
                "email": email,
                "username": username,
                "password": password,
                "full_name": full_name or username,
            },
            timeout=15,
        )
        return {"status": response.status_code, "data": response.json()}


def test_role_based_workflow() -> None:
    print("=" * 70)
    print("ROLE-BASED WORKFLOW CHECK (CURRENT ARCHITECTURE)")
    print("=" * 70)

    print("\n[TEST 1] Public registration disabled")
    print("-" * 70)
    probe = TestClient()
    result = probe.attempt_public_register(
        "doctor1@hospital.com",
        "doctor_user1",
        "secure_password_123",
        "Dr. Jane Smith",
    )
    if result["status"] == 403:
        print(f"PASS: register blocked -> {result['data'].get('detail')}")
    else:
        print(f"FAIL: unexpected status {result['status']} -> {result['data']}")

    print("\n[TEST 2] Non-director cannot create doctor")
    print("-" * 70)
    doctor_client = TestClient()
    if not doctor_client.login("doctor1@hospital.com", "secure_password_123"):
        print("SKIP: doctor login failed (seed/provision a doctor account first).")
    else:
        result = doctor_client.create_doctor(
            "doctor2@hospital.com",
            "doctor_user2",
            "password2",
            "Dr. John Doe",
        )
        if result["status"] == 403:
            print(f"PASS: doctor creation blocked for non-director -> {result['data'].get('detail')}")
        else:
            print(f"INFO: status {result['status']} -> {result['data']}")

    print("\nCurrent provisioning chain:")
    print("1. Create first admin: python backend/scripts/create_admin.py ...")
    print("2. ADMIN creates DIRECTOR via POST /api/v1/admin/directors")
    print("3. DIRECTOR creates DOCTOR via POST /api/v1/directors/doctors")


if __name__ == "__main__":
    test_role_based_workflow()
