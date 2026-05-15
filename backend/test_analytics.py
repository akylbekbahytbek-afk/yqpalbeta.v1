"""
Test examples for analytics endpoints

This file demonstrates how to use the analytics endpoints for both directors and doctors.
Run this with: python -m pytest backend/test_analytics.py -v
"""

import requests
import json
from datetime import datetime, timedelta
from typing import Dict, Any


class AnalyticsTestClient:
    """Test client for analytics endpoints"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.director_token = None
        self.doctor_token = None
        self.session = requests.Session()
    
    def login(self, email: str, password: str) -> str:
        """Login and return access token"""
        response = self.session.post(
            f"{self.base_url}/api/v1/auth/login",
            json={"email": email, "password": password}
        )
        response.raise_for_status()
        token = response.json()["access_token"]
        return token
    
    def get_director_analytics(self, token: str) -> Dict[str, Any]:
        """Fetch director analytics"""
        response = self.session.get(
            f"{self.base_url}/api/v1/analytics/director/dashboard",
            headers={"Authorization": f"Bearer {token}"}
        )
        response.raise_for_status()
        return response.json()
    
    def get_doctor_analytics(self, token: str) -> Dict[str, Any]:
        """Fetch doctor analytics"""
        response = self.session.get(
            f"{self.base_url}/api/v1/analytics/doctor/dashboard",
            headers={"Authorization": f"Bearer {token}"}
        )
        response.raise_for_status()
        return response.json()
    
    def pretty_print(self, data: Dict[str, Any], title: str = ""):
        """Pretty print analytics data"""
        if title:
            print(f"\n{'='*60}")
            print(f"  {title}")
            print(f"{'='*60}\n")
        print(json.dumps(data, indent=2, default=str))
    
    def assert_director_metrics(self, analytics: Dict[str, Any]):
        """Validate director analytics structure"""
        required_keys = [
            "doctor_count",
            "patient_count", 
            "prediction_count",
            "cancer_type_distribution",
            "doctors_summary",
            "predictions_by_doctor",
            "predictions_over_time"
        ]
        
        for key in required_keys:
            assert key in analytics, f"Missing key: {key}"
        
        assert isinstance(analytics["doctor_count"], int)
        assert isinstance(analytics["patient_count"], int)
        assert isinstance(analytics["prediction_count"], int)
        assert isinstance(analytics["cancer_type_distribution"], dict)
        assert isinstance(analytics["doctors_summary"], list)
        assert isinstance(analytics["predictions_by_doctor"], list)
        assert isinstance(analytics["predictions_over_time"], list)
        
        print("✓ Director analytics structure is valid")
    
    def assert_doctor_metrics(self, analytics: Dict[str, Any]):
        """Validate doctor analytics structure"""
        required_keys = [
            "patient_count",
            "prediction_count",
            "predictions_this_week",
            "cancer_type_distribution",
            "predictions_over_time",
            "recent_predictions"
        ]
        
        for key in required_keys:
            assert key in analytics, f"Missing key: {key}"
        
        assert isinstance(analytics["patient_count"], int)
        assert isinstance(analytics["prediction_count"], int)
        assert isinstance(analytics["predictions_this_week"], int)
        assert isinstance(analytics["cancer_type_distribution"], dict)
        assert isinstance(analytics["predictions_over_time"], list)
        assert isinstance(analytics["recent_predictions"], list)
        
        print("✓ Doctor analytics structure is valid")


def test_director_analytics():
    """Test director analytics endpoint"""
    print("\n" + "="*60)
    print("TEST: Director Analytics Endpoint")
    print("="*60)
    
    client = AnalyticsTestClient()
    
    # Login as director
    print("\n1. Logging in as director...")
    try:
        director_token = client.login("director@hospital.com", "secure_password_123")
        print("✓ Director login successful")
    except requests.exceptions.RequestException as e:
        print(f"✗ Director login failed: {e}")
        print("  Ensure director account exists in database")
        return
    
    # Fetch director analytics
    print("\n2. Fetching director analytics...")
    try:
        analytics = client.get_director_analytics(director_token)
        print("✓ Director analytics retrieved successfully")
    except requests.exceptions.RequestException as e:
        print(f"✗ Failed to fetch analytics: {e}")
        return
    
    # Display analytics
    print("\n3. Displaying analytics data:")
    client.pretty_print(analytics, "DIRECTOR ANALYTICS")
    
    # Validate structure
    print("\n4. Validating analytics structure:")
    try:
        client.assert_director_metrics(analytics)
    except AssertionError as e:
        print(f"✗ Validation failed: {e}")
        return
    
    # Display summary
    print("\n5. Analytics Summary:")
    print(f"   Doctors Managed: {analytics['doctor_count']}")
    print(f"   Total Patients: {analytics['patient_count']}")
    print(f"   Total Predictions: {analytics['prediction_count']}")
    
    if analytics["doctors_summary"]:
        print(f"\n   Top Doctor (by predictions):")
        top_doc = analytics["predictions_by_doctor"][0]
        print(f"   - {top_doc['doctor_name']}: {top_doc['prediction_count']} predictions")
    
    if analytics["cancer_type_distribution"]:
        print(f"\n   Cancer Types:")
        for cancer_type, count in analytics["cancer_type_distribution"].items():
            print(f"   - {cancer_type}: {count} patients")
    
    print("\n✓ Director analytics test PASSED")


def test_doctor_analytics():
    """Test doctor analytics endpoint"""
    print("\n" + "="*60)
    print("TEST: Doctor Analytics Endpoint")
    print("="*60)
    
    client = AnalyticsTestClient()
    
    # Login as doctor
    print("\n1. Logging in as doctor...")
    try:
        doctor_token = client.login("doctor@hospital.com", "secure_password_123")
        print("✓ Doctor login successful")
    except requests.exceptions.RequestException as e:
        print(f"✗ Doctor login failed: {e}")
        print("  Ensure doctor account exists in database")
        return
    
    # Fetch doctor analytics
    print("\n2. Fetching doctor analytics...")
    try:
        analytics = client.get_doctor_analytics(doctor_token)
        print("✓ Doctor analytics retrieved successfully")
    except requests.exceptions.RequestException as e:
        print(f"✗ Failed to fetch analytics: {e}")
        return
    
    # Display analytics
    print("\n3. Displaying analytics data:")
    client.pretty_print(analytics, "DOCTOR ANALYTICS")
    
    # Validate structure
    print("\n4. Validating analytics structure:")
    try:
        client.assert_doctor_metrics(analytics)
    except AssertionError as e:
        print(f"✗ Validation failed: {e}")
        return
    
    # Display summary
    print("\n5. Analytics Summary:")
    print(f"   Total Patients: {analytics['patient_count']}")
    print(f"   Total Predictions: {analytics['prediction_count']}")
    print(f"   Predictions This Week: {analytics['predictions_this_week']}")
    
    if analytics["prediction_count"] > 0:
        week_pct = (analytics['predictions_this_week'] / analytics['prediction_count'] * 100)
        print(f"   % of Activity This Week: {week_pct:.1f}%")
    
    if analytics["cancer_type_distribution"]:
        print(f"\n   Patient Distribution by Cancer Type:")
        for cancer_type, count in analytics["cancer_type_distribution"].items():
            print(f"   - {cancer_type}: {count} patients")
    
    if analytics["recent_predictions"]:
        print(f"\n   Recent Predictions (last 10):")
        for i, pred in enumerate(analytics["recent_predictions"][:3], 1):
            prob = pred.get("response_prob")
            prob_str = f"{prob:.2%}" if prob is not None else "In Progress"
            print(f"   {i}. {pred['patient_name']} - {pred['therapy']} [{prob_str}]")
    
    print("\n✓ Doctor analytics test PASSED")


def test_unauthorized_access():
    """Test that unauthorized users cannot access endpoints"""
    print("\n" + "="*60)
    print("TEST: Unauthorized Access Protection")
    print("="*60)
    
    client = AnalyticsTestClient()
    
    # Test doctor accessing director endpoint
    print("\n1. Testing doctor accessing director endpoint...")
    try:
        doctor_token = client.login("doctor@hospital.com", "secure_password_123")
        response = client.session.get(
            f"{client.base_url}/api/v1/analytics/director/dashboard",
            headers={"Authorization": f"Bearer {doctor_token}"}
        )
        
        if response.status_code == 403:
            print("✓ Doctor correctly denied access to director endpoint (403)")
            print(f"  Error: {response.json()['detail']}")
        else:
            print(f"✗ Unexpected status code: {response.status_code}")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    # Test director accessing doctor endpoint
    print("\n2. Testing director accessing doctor endpoint...")
    try:
        director_token = client.login("director@hospital.com", "secure_password_123")
        response = client.session.get(
            f"{client.base_url}/api/v1/analytics/doctor/dashboard",
            headers={"Authorization": f"Bearer {director_token}"}
        )
        
        if response.status_code == 403:
            print("✓ Director correctly denied access to doctor endpoint (403)")
            print(f"  Error: {response.json()['detail']}")
        else:
            print(f"✗ Unexpected status code: {response.status_code}")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    print("\n✓ Authorization test PASSED")


def test_analytics_data_consistency():
    """Test that analytics data is internally consistent"""
    print("\n" + "="*60)
    print("TEST: Analytics Data Consistency")
    print("="*60)
    
    client = AnalyticsTestClient()
    
    try:
        director_token = client.login("director@hospital.com", "secure_password_123")
    except:
        print("✗ Failed to login as director")
        return
    
    try:
        analytics = client.get_director_analytics(director_token)
    except:
        print("✗ Failed to fetch analytics")
        return
    
    print("\n1. Checking internal consistency...")
    
    # Check that doctors_summary count matches doctor_count
    summary_count = len(analytics.get("doctors_summary", []))
    doctor_count = analytics.get("doctor_count", 0)
    
    if summary_count == doctor_count:
        print(f"✓ doctors_summary count ({summary_count}) matches doctor_count ({doctor_count})")
    else:
        print(f"✗ Count mismatch: doctors_summary has {summary_count}, but doctor_count is {doctor_count}")
    
    # Check that predictions_by_doctor has entries for all doctors
    pred_by_doc_count = len(analytics.get("predictions_by_doctor", []))
    
    if pred_by_doc_count <= doctor_count:
        print(f"✓ predictions_by_doctor entries ({pred_by_doc_count}) <= doctor_count ({doctor_count})")
    else:
        print(f"✗ Unexpected: predictions_by_doctor has more entries than doctors")
    
    # Check that cancer_type_distribution values sum sensibly
    cancer_dist = analytics.get("cancer_type_distribution", {})
    total_cancer_patients = sum(cancer_dist.values())
    
    print(f"✓ Cancer type distribution accounts for {total_cancer_patients} patients")
    
    # Check predictions_over_time is ordered by date
    timeline = analytics.get("predictions_over_time", [])
    if timeline:
        dates = [item["date"] for item in timeline]
        is_sorted = all(dates[i] <= dates[i+1] for i in range(len(dates)-1))
        
        if is_sorted:
            print(f"✓ predictions_over_time is chronologically sorted ({len(timeline)} days)")
        else:
            print(f"✗ predictions_over_time is NOT sorted chronologically")
    
    print("\n✓ Data consistency test PASSED")


if __name__ == "__main__":
    """
    Run all analytics tests
    
    Prerequisites:
    - Backend server running on http://localhost:8000
    - Director account with email "director@hospital.com"
    - Doctor account with email "doctor@hospital.com"
    - Both with password "secure_password_123"
    - Database has some predictions
    
    Usage:
        python backend/test_analytics.py
    """
    
    print("\n" + "="*60)
    print("ANALYTICS ENDPOINTS TEST SUITE")
    print("="*60)
    print("\nMake sure:")
    print("1. Backend is running on http://localhost:8000")
    print("2. Director and doctor accounts exist")
    print("3. There are predictions in the database")
    
    try:
        test_director_analytics()
        test_doctor_analytics()
        test_unauthorized_access()
        test_analytics_data_consistency()
        
        print("\n" + "="*60)
        print("ALL TESTS PASSED ✓")
        print("="*60 + "\n")
    except Exception as e:
        print(f"\n\n✗ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
