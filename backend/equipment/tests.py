"""
Tests for Chemical Equipment Parameter Visualizer API and CSV processing.
"""
import io
from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status

from .utils import validate_csv_columns, parse_csv_file, compute_analytics, REQUIRED_COLUMNS
from .models import Dataset

User = get_user_model()

# Minimal valid CSV content
VALID_CSV = b"""Equipment Name,Type,Flowrate,Pressure,Temperature
Pump-001,Pump,100.5,10.2,45.0
Valve-001,Valve,0,15.0,50.0
"""


class CSVValidationTests(TestCase):
    """Tests for CSV validation and analytics utils."""

    def test_validate_csv_columns_all_present(self):
        import pandas as pd
        df = pd.read_csv(io.StringIO(VALID_CSV.decode('utf-8')))
        valid, msg = validate_csv_columns(df)
        self.assertTrue(valid)
        self.assertEqual(msg, "")

    def test_validate_csv_columns_missing_column(self):
        import pandas as pd
        df = pd.DataFrame({"Equipment Name": [1], "Type": [2]})  # missing Flowrate, Pressure, Temperature
        valid, msg = validate_csv_columns(df)
        self.assertFalse(valid)
        self.assertIn("Missing required columns", msg)
        self.assertIn("Flowrate", msg)

    def test_parse_csv_file_valid(self):
        success, msg, df = parse_csv_file(VALID_CSV)
        self.assertTrue(success)
        self.assertEqual(msg, "")
        self.assertEqual(len(df), 2)

    def test_parse_csv_file_empty(self):
        success, msg, df = parse_csv_file(b"")
        self.assertFalse(success)
        self.assertIn("empty", msg.lower())

    def test_parse_csv_file_wrong_columns(self):
        bad_csv = b"Name,Value\nA,1\nB,2\n"
        success, msg, df = parse_csv_file(bad_csv)
        self.assertFalse(success)
        self.assertIn("Missing required columns", msg)

    def test_compute_analytics_returns_expected_keys(self):
        success, _, df = parse_csv_file(VALID_CSV)
        self.assertTrue(success)
        result = compute_analytics(df)
        self.assertIn("total_equipment", result)
        self.assertIn("avg_flowrate", result)
        self.assertIn("avg_pressure", result)
        self.assertIn("avg_temperature", result)
        self.assertIn("equipment_distribution", result)
        self.assertIn("equipment_data", result)
        self.assertEqual(result["total_equipment"], 2)


class HealthAPITests(TestCase):
    """Health endpoint is public and returns ok."""

    def setUp(self):
        self.client = APIClient()

    def test_health_returns_ok(self):
        response = self.client.get("/api/health/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()
        self.assertEqual(data.get("status"), "ok")


class AuthAndSummaryAPITests(TestCase):
    """Login and summary API (auth required)."""

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username="testuser", password="testpass123")

    def test_login_success(self):
        response = self.client.post(
            "/api/auth/login/",
            {"username": "testuser", "password": "testpass123"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()
        self.assertIn("token", data)
        self.assertIn("user", data)

    def test_login_invalid_credentials(self):
        response = self.client.post(
            "/api/auth/login/",
            {"username": "testuser", "password": "wrong"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_summary_requires_auth(self):
        response = self.client.get("/api/summary/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_summary_no_datasets_returns_404(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get("/api/summary/")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertIn("error", response.json())
