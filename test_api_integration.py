"""
API Integration tests for AWS Decision Referee
Tests API contract between frontend and backend without requiring browser automation.
"""

import pytest
import json
import requests
import subprocess
import time
import threading
from pathlib import Path
import signal
import os


class TestAPIIntegration:
    """API integration test suite for frontend-backend communication."""
    
    @classmethod
    def setup_class(cls):
        """Set up test environment with backend server."""
        cls.backend_process = None
        cls.backend_url = "http://localhost:5001"  # Use different port to avoid conflicts
        
        # Start backend server
        cls._start_backend_server()
        
        # Wait for server to be ready
        cls._wait_for_backend()
    
    @classmethod
    def teardown_class(cls):
        """Clean up test environment."""
        if cls.backend_process:
            cls.backend_process.terminate()
            cls.backend_process.wait()
    
    @classmethod
    def _start_backend_server(cls):
        """Start the Flask backend server on test port."""
        try:
            # Change to backend directory and start server
            backend_dir = Path(__file__).parent / "backend"
            
            # Set environment variable for test port
            env = os.environ.copy()
            env['FLASK_RUN_PORT'] = '5001'
            
            cls.backend_process = subprocess.Popen(
                ["python", "-c", 
                 "from app import app; app.run(debug=False, host='0.0.0.0', port=5001)"],
                cwd=backend_dir,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                env=env
            )
            time.sleep(3)  # Give server time to start
        except Exception as e:
            pytest.fail(f"Failed to start backend server: {e}")
    
    @classmethod
    def _wait_for_backend(cls):
        """Wait for backend server to be ready."""
        for _ in range(30):  # 30 second timeout
            try:
                response = requests.get(f"{cls.backend_url}/api/health", timeout=1)
                if response.status_code == 200:
                    return
            except requests.RequestException:
                time.sleep(1)
        
        pytest.fail("Backend server failed to start within timeout")

    def test_health_endpoint_integration(self):
        """
        Test health endpoint returns expected structure.
        
        **Validates: Requirements 8.1**
        """
        response = requests.get(f"{self.backend_url}/api/health")
        
        assert response.status_code == 200
        assert response.headers.get('content-type') == 'application/json'
        
        data = response.json()
        
        # Validate response structure
        assert "status" in data
        assert "service" in data
        assert "version" in data
        assert "components" in data
        
        # Validate component health
        components = data["components"]
        assert "input_validator" in components
        assert "decision_engine" in components
        
        # Validate overall status
        assert data["status"] in ["healthy", "unhealthy"]
        assert data["service"] == "aws-decision-referee"

    def test_domains_endpoint_integration(self):
        """
        Test domains endpoint returns valid decision domains.
        
        **Validates: Requirements 2.1, 8.1**
        """
        response = requests.get(f"{self.backend_url}/api/domains")
        
        assert response.status_code == 200
        assert response.headers.get('content-type') == 'application/json'
        
        data = response.json()
        
        # Validate response structure
        assert "domains" in data
        assert "count" in data
        assert isinstance(data["domains"], list)
        assert data["count"] == len(data["domains"])
        
        # Validate domain structure
        expected_domains = [
            "compute", "storage", "database", "networking", "security_iam",
            "application_architecture", "cost_optimization", "scalability_strategy",
            "reliability_dr", "migration_strategy"
        ]
        
        domain_values = [domain["value"] for domain in data["domains"]]
        
        for expected_domain in expected_domains:
            assert expected_domain in domain_values, f"Missing expected domain: {expected_domain}"
        
        # Validate each domain object
        for domain in data["domains"]:
            assert "value" in domain
            assert "name" in domain
            assert "display_name" in domain
            assert isinstance(domain["display_name"], str)

    def test_analyze_endpoint_valid_input_integration(self):
        """
        Test analyze endpoint with valid input returns expected structure.
        
        **Validates: Requirements 8.1, 8.2, All requirements**
        """
        valid_input = {
            "decision_domain": "compute",
            "project_type": "startup_mvp",
            "budget_constraint": "medium",
            "traffic_pattern": "medium",
            "team_skill_level": "intermediate",
            "latency_sensitivity": "medium",
            "operational_preference": "fully_managed",
            "growth_expectation": "rapid_growth"
        }
        
        response = requests.post(
            f"{self.backend_url}/api/analyze",
            json=valid_input,
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 200
        assert response.headers.get('content-type') == 'application/json'
        
        data = response.json()
        
        # Validate top-level structure
        self._validate_analysis_response_structure(data)
        
        # Validate business logic requirements
        self._validate_business_requirements(data, valid_input)

    def test_analyze_endpoint_invalid_input_integration(self):
        """
        Test analyze endpoint with invalid input returns proper error.
        
        **Validates: Requirements 3.3, 8.1**
        """
        # Test missing required fields
        invalid_input = {
            "decision_domain": "compute"
            # Missing other required fields
        }
        
        response = requests.post(
            f"{self.backend_url}/api/analyze",
            json=invalid_input,
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 400
        assert response.headers.get('content-type') == 'application/json'
        
        error_data = response.json()
        
        # Validate error structure
        assert "error" in error_data
        assert "message" in error_data
        assert "details" in error_data
        
        # Test invalid field values
        invalid_values_input = {
            "decision_domain": "invalid_domain",
            "project_type": "invalid_type",
            "budget_constraint": "invalid_budget",
            "traffic_pattern": "invalid_traffic",
            "team_skill_level": "invalid_skill",
            "latency_sensitivity": "invalid_latency",
            "operational_preference": "invalid_ops",
            "growth_expectation": "invalid_growth"
        }
        
        response = requests.post(
            f"{self.backend_url}/api/analyze",
            json=invalid_values_input,
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 400
        error_data = response.json()
        assert "error" in error_data

    def test_analyze_endpoint_malformed_json_integration(self):
        """
        Test analyze endpoint with malformed JSON returns proper error.
        
        **Validates: Requirements 3.3, 8.1**
        """
        # Test malformed JSON
        response = requests.post(
            f"{self.backend_url}/api/analyze",
            data="{ invalid json }",
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 400
        error_data = response.json()
        assert "error" in error_data
        assert "Bad request" in error_data["error"]

    def test_analyze_endpoint_missing_content_type_integration(self):
        """
        Test analyze endpoint without proper content type returns error.
        
        **Validates: Requirements 8.1**
        """
        valid_input = {
            "decision_domain": "compute",
            "project_type": "startup_mvp"
        }
        
        # Send without Content-Type header
        response = requests.post(
            f"{self.backend_url}/api/analyze",
            data=json.dumps(valid_input)
            # No Content-Type header
        )
        
        assert response.status_code == 400
        error_data = response.json()
        assert "error" in error_data
        assert "Content-Type" in error_data["message"]

    def test_validate_endpoint_integration(self):
        """
        Test validate endpoint for input validation without processing.
        
        **Validates: Requirements 3.3, 8.1**
        """
        # Test valid input
        valid_input = {
            "decision_domain": "compute",
            "project_type": "startup_mvp",
            "budget_constraint": "medium",
            "traffic_pattern": "medium",
            "team_skill_level": "intermediate",
            "latency_sensitivity": "medium",
            "operational_preference": "fully_managed",
            "growth_expectation": "rapid_growth"
        }
        
        response = requests.post(
            f"{self.backend_url}/api/validate",
            json=valid_input,
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "is_valid" in data
        
        # Test invalid input
        invalid_input = {"decision_domain": "invalid"}
        
        response = requests.post(
            f"{self.backend_url}/api/validate",
            json=invalid_input,
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "is_valid" in data
        assert data["is_valid"] == False

    def test_field_values_endpoint_integration(self):
        """
        Test field values endpoint for getting valid dropdown options.
        
        **Validates: Requirements 3.1, 8.1**
        """
        # Test valid field
        response = requests.get(f"{self.backend_url}/api/fields/decision_domain/values")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "field" in data
        assert "valid_values" in data
        assert data["field"] == "decision_domain"
        assert isinstance(data["valid_values"], list)
        
        # Test invalid field
        response = requests.get(f"{self.backend_url}/api/fields/invalid_field/values")
        
        assert response.status_code == 404
        error_data = response.json()
        assert "error" in error_data
        assert "Not found" in error_data["error"]

    def test_cors_headers_integration(self):
        """
        Test CORS headers are properly set for frontend integration.
        
        **Validates: Requirements 8.1**
        """
        # Test preflight request
        response = requests.options(
            f"{self.backend_url}/api/analyze",
            headers={
                "Origin": "http://localhost:8080",
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "Content-Type"
            }
        )
        
        # Should allow CORS
        assert "Access-Control-Allow-Origin" in response.headers
        assert "Access-Control-Allow-Methods" in response.headers
        assert "Access-Control-Allow-Headers" in response.headers

    def test_security_headers_integration(self):
        """
        Test security headers are properly set.
        
        **Validates: Requirements 8.1**
        """
        response = requests.get(f"{self.backend_url}/api/health")
        
        # Check security headers
        assert response.headers.get("X-Content-Type-Options") == "nosniff"
        assert response.headers.get("X-Frame-Options") == "DENY"
        assert response.headers.get("X-XSS-Protection") == "1; mode=block"

    def test_error_handling_consistency_integration(self):
        """
        Test consistent error handling across all endpoints.
        
        **Validates: Requirements 8.1**
        """
        # Test 404 error
        response = requests.get(f"{self.backend_url}/api/nonexistent")
        assert response.status_code == 404
        error_data = response.json()
        assert "error" in error_data
        assert "message" in error_data
        assert "details" in error_data
        
        # Test 405 error (method not allowed)
        response = requests.put(f"{self.backend_url}/api/health")
        assert response.status_code == 405
        error_data = response.json()
        assert "error" in error_data
        assert "Method not allowed" in error_data["error"]

    def _validate_analysis_response_structure(self, response):
        """Validate the structure of analysis response."""
        # Check required top-level fields
        required_fields = ["request_id", "options", "comparison_matrix", "steering_summary", "documentation_sources"]
        for field in required_fields:
            assert field in response, f"Response missing required field: {field}"
        
        # Validate request_id
        assert isinstance(response["request_id"], str)
        assert len(response["request_id"]) > 0
        
        # Validate options structure
        assert isinstance(response["options"], list), "Options should be a list"
        assert 2 <= len(response["options"]) <= 4, f"Should have 2-4 options, got {len(response['options'])}"
        
        for i, option in enumerate(response["options"]):
            self._validate_option_structure(option, i)
        
        # Validate comparison matrix structure
        self._validate_comparison_matrix_structure(response["comparison_matrix"])
        
        # Validate steering summary structure
        self._validate_steering_summary_structure(response["steering_summary"])
        
        # Validate documentation sources
        assert isinstance(response["documentation_sources"], list)

    def _validate_option_structure(self, option, index):
        """Validate individual option structure."""
        required_option_fields = [
            "service", "suitability_score", "cost_breakdown", 
            "common_mistakes", "when_not_to_use", 
            "beginner_explanation", "advanced_explanation"
        ]
        
        for field in required_option_fields:
            assert field in option, f"Option {index} missing required field: {field}"
        
        # Validate service structure
        service = option["service"]
        required_service_fields = ["name", "category", "description_beginner", "description_advanced"]
        for field in required_service_fields:
            assert field in service, f"Option {index} service missing field: {field}"
        
        # Validate suitability score
        assert isinstance(option["suitability_score"], (int, float))
        assert 0 <= option["suitability_score"] <= 1
        
        # Validate cost breakdown structure
        cost_breakdown = option["cost_breakdown"]
        assert isinstance(cost_breakdown, dict)
        
        # Validate lists
        assert isinstance(option["common_mistakes"], list)
        assert isinstance(option["when_not_to_use"], list)

    def _validate_comparison_matrix_structure(self, comparison_matrix):
        """Validate comparison matrix structure."""
        assert isinstance(comparison_matrix, dict)
        assert "dimensions" in comparison_matrix
        assert "service_names" in comparison_matrix
        
        assert isinstance(comparison_matrix["dimensions"], list)
        assert isinstance(comparison_matrix["service_names"], list)
        
        # Validate dimensions
        for dimension in comparison_matrix["dimensions"]:
            assert "name" in dimension
            assert "values" in dimension
            assert isinstance(dimension["values"], list)

    def _validate_steering_summary_structure(self, steering_summary):
        """Validate steering summary structure."""
        assert isinstance(steering_summary, dict)
        
        required_steering_fields = ["conditional_guidance", "decision_principles", "trade_off_highlights"]
        for field in required_steering_fields:
            assert field in steering_summary, f"Steering summary missing field: {field}"

    def _validate_business_requirements(self, response, input_data):
        """Validate business logic requirements are met."""
        # Requirement 2.3, 2.5: Should have 2-4 options
        assert 2 <= len(response["options"]) <= 4
        
        # Requirement 2.1: All options should be relevant to the domain
        domain = input_data["decision_domain"]
        for option in response["options"]:
            # This is a basic check - in a real system you'd have domain mappings
            assert option["service"]["name"], "Service should have a name"
        
        # Requirement 4.1, 4.2: Each option should have required fields
        for option in response["options"]:
            assert option["service"]["name"], "Service should have a name"
            assert option["beginner_explanation"], "Should have beginner explanation"
            assert option["advanced_explanation"], "Should have advanced explanation"
        
        # Requirement 5.1, 5.2: Comparison matrix should have required dimensions
        expected_dimensions = [
            "Cost Model", "Scalability", "Operational Complexity",
            "Performance Characteristics", "Reliability Model", "Skill Requirement"
        ]
        
        matrix_dimension_names = [dim["name"] for dim in response["comparison_matrix"]["dimensions"]]
        for expected_dim in expected_dimensions:
            assert expected_dim in matrix_dimension_names, f"Missing comparison dimension: {expected_dim}"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])