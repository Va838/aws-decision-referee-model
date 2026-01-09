"""
Comprehensive Integration tests for AWS Decision Referee
Tests complete decision analysis workflows, API contract validation, and error scenarios.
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


class TestComprehensiveIntegration:
    """Comprehensive integration test suite for complete workflows."""
    
    @classmethod
    def setup_class(cls):
        """Set up test environment with backend server."""
        cls.backend_process = None
        cls.backend_url = "http://localhost:5002"  # Use different port to avoid conflicts
        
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
            # Start server in backend directory
            backend_dir = Path(__file__).parent / "backend"
            env = os.environ.copy()
            env['FLASK_RUN_PORT'] = '5002'
            
            cls.backend_process = subprocess.Popen(
                ["python", "-c", 
                 "from app import app; app.run(debug=False, host='0.0.0.0', port=5002)"],
                cwd=backend_dir,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                env=env
            )
            time.sleep(4)  # Give server time to start
        except Exception as e:
            pytest.fail(f"Failed to start backend server: {e}")
    
    @classmethod
    def _wait_for_backend(cls):
        """Wait for backend server to be ready."""
        for _ in range(30):  # 30 second timeout
            try:
                response = requests.get(f"{cls.backend_url}/api/health", timeout=2)
                if response.status_code == 200:
                    return
            except requests.RequestException:
                time.sleep(1)
        
        pytest.fail("Backend server failed to start within timeout")

    def test_complete_compute_decision_workflow(self):
        """
        Test complete decision analysis workflow for compute domain.
        
        **Validates: All requirements**
        """
        # Test compute domain with startup MVP scenario
        compute_input = {
            "decision_domain": "compute",
            "project_type": "startup_mvp",
            "budget_constraint": "low",
            "traffic_pattern": "low",
            "team_skill_level": "beginner",
            "latency_sensitivity": "medium",
            "operational_preference": "fully_managed",
            "growth_expectation": "rapid_growth"
        }
        
        response = requests.post(
            f"{self.backend_url}/api/analyze",
            json=compute_input,
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Validate complete workflow requirements
        self._validate_complete_workflow_requirements(data, compute_input)
        
        # Validate compute-specific requirements
        self._validate_compute_domain_requirements(data)

    def test_complete_storage_decision_workflow(self):
        """
        Test complete decision analysis workflow for storage domain.
        
        **Validates: All requirements**
        """
        storage_input = {
            "decision_domain": "storage",
            "project_type": "enterprise_system",
            "budget_constraint": "high",
            "traffic_pattern": "high",
            "team_skill_level": "advanced",
            "latency_sensitivity": "high",
            "operational_preference": "some_operations_ok",
            "growth_expectation": "stable"
        }
        
        response = requests.post(
            f"{self.backend_url}/api/analyze",
            json=storage_input,
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Validate complete workflow requirements
        self._validate_complete_workflow_requirements(data, storage_input)
        
        # Validate storage-specific requirements
        self._validate_storage_domain_requirements(data)

    def test_complete_database_decision_workflow(self):
        """
        Test complete decision analysis workflow for database domain.
        
        **Validates: All requirements**
        """
        database_input = {
            "decision_domain": "database",
            "project_type": "saas_application",
            "budget_constraint": "medium",
            "traffic_pattern": "spiky",
            "team_skill_level": "intermediate",
            "latency_sensitivity": "low",
            "operational_preference": "fully_managed",
            "growth_expectation": "unpredictable"
        }
        
        response = requests.post(
            f"{self.backend_url}/api/analyze",
            json=database_input,
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Validate complete workflow requirements
        self._validate_complete_workflow_requirements(data, database_input)
        
        # Validate database-specific requirements
        self._validate_database_domain_requirements(data)

    def test_api_contract_comprehensive_validation(self):
        """
        Test comprehensive API contract validation across all endpoints.
        
        **Validates: Requirements 8.1, 8.2**
        """
        # Test health endpoint contract
        health_response = requests.get(f"{self.backend_url}/api/health")
        assert health_response.status_code == 200
        health_data = health_response.json()
        
        # Validate health endpoint contract
        required_health_fields = ["status", "service", "version", "components"]
        for field in required_health_fields:
            assert field in health_data, f"Health endpoint missing field: {field}"
        
        # Test domains endpoint contract
        domains_response = requests.get(f"{self.backend_url}/api/domains")
        assert domains_response.status_code == 200
        domains_data = domains_response.json()
        
        # Validate domains endpoint contract
        assert "domains" in domains_data
        assert "count" in domains_data
        assert len(domains_data["domains"]) == domains_data["count"]
        
        # Test field values endpoint contract
        field_response = requests.get(f"{self.backend_url}/api/field-values/project_type")
        assert field_response.status_code == 200
        field_data = field_response.json()
        
        # Validate field values endpoint contract
        assert "field_name" in field_data
        assert "values" in field_data
        assert isinstance(field_data["values"], list)

    def test_error_scenarios_comprehensive(self):
        """
        Test comprehensive error scenarios and edge cases.
        
        **Validates: Requirements 3.3, 8.1**
        """
        # Test malformed JSON
        malformed_response = requests.post(
            f"{self.backend_url}/api/analyze",
            data="invalid json",
            headers={"Content-Type": "application/json"}
        )
        assert malformed_response.status_code == 400
        
        # Test missing content type
        no_content_type_response = requests.post(
            f"{self.backend_url}/api/analyze",
            json={"decision_domain": "compute"}
        )
        # Should still work with proper JSON
        assert no_content_type_response.status_code in [200, 400]  # Depends on validation
        
        # Test empty request body
        empty_response = requests.post(
            f"{self.backend_url}/api/analyze",
            json={},
            headers={"Content-Type": "application/json"}
        )
        assert empty_response.status_code == 400
        
        # Test invalid field combinations
        invalid_combo_input = {
            "decision_domain": "compute",
            "project_type": "student_project",
            "budget_constraint": "free_tier_only",
            "traffic_pattern": "high",
            "team_skill_level": "beginner",
            "latency_sensitivity": "high",
            "operational_preference": "full_control_required",
            "growth_expectation": "rapid_growth"
        }
        
        combo_response = requests.post(
            f"{self.backend_url}/api/analyze",
            json=invalid_combo_input,
            headers={"Content-Type": "application/json"}
        )
        
        # Should either succeed with warnings or fail with validation error
        assert combo_response.status_code in [200, 400]
        
        if combo_response.status_code == 200:
            # If it succeeds, should have constraint warnings
            combo_data = combo_response.json()
            # Check for warnings in steering summary or options
            assert "steering_summary" in combo_data

    def test_deterministic_behavior_validation(self):
        """
        Test deterministic behavior across multiple identical requests.
        
        **Validates: Requirements 8.2, 8.3**
        """
        test_input = {
            "decision_domain": "compute",
            "project_type": "startup_mvp",
            "budget_constraint": "medium",
            "traffic_pattern": "medium",
            "team_skill_level": "intermediate",
            "latency_sensitivity": "medium",
            "operational_preference": "fully_managed",
            "growth_expectation": "rapid_growth"
        }
        
        # Make multiple identical requests
        responses = []
        for _ in range(3):
            response = requests.post(
                f"{self.backend_url}/api/analyze",
                json=test_input,
                headers={"Content-Type": "application/json"}
            )
            assert response.status_code == 200
            responses.append(response.json())
        
        # Validate deterministic behavior
        first_response = responses[0]
        
        for i, response in enumerate(responses[1:], 1):
            # Compare key deterministic fields
            assert len(response["options"]) == len(first_response["options"]), \
                f"Response {i} has different number of options"
            
            # Compare service names (should be identical)
            first_services = [opt["service"]["name"] for opt in first_response["options"]]
            response_services = [opt["service"]["name"] for opt in response["options"]]
            assert first_services == response_services, \
                f"Response {i} has different services: {response_services} vs {first_services}"
            
            # Compare suitability scores (should be identical)
            first_scores = [opt["suitability_score"] for opt in first_response["options"]]
            response_scores = [opt["suitability_score"] for opt in response["options"]]
            assert first_scores == response_scores, \
                f"Response {i} has different suitability scores"

    def test_all_domains_workflow_validation(self):
        """
        Test workflow validation across all supported domains.
        
        **Validates: Requirements 2.1, 2.3, 2.5**
        """
        # Get all available domains
        domains_response = requests.get(f"{self.backend_url}/api/domains")
        assert domains_response.status_code == 200
        domains_data = domains_response.json()
        
        base_input = {
            "project_type": "startup_mvp",
            "budget_constraint": "medium",
            "traffic_pattern": "medium",
            "team_skill_level": "intermediate",
            "latency_sensitivity": "medium",
            "operational_preference": "fully_managed",
            "growth_expectation": "rapid_growth"
        }
        
        # Test each domain
        for domain in domains_data["domains"]:
            domain_input = base_input.copy()
            domain_input["decision_domain"] = domain["value"]
            
            response = requests.post(
                f"{self.backend_url}/api/analyze",
                json=domain_input,
                headers={"Content-Type": "application/json"}
            )
            
            assert response.status_code == 200, f"Domain {domain['value']} failed"
            data = response.json()
            
            # Validate domain-specific requirements
            assert 2 <= len(data["options"]) <= 4, \
                f"Domain {domain['value']} returned {len(data['options'])} options"
            
            # Validate all options are relevant to domain
            for option in data["options"]:
                assert option["service"]["name"], \
                    f"Domain {domain['value']} has option without service name"

    def test_constraint_validation_comprehensive(self):
        """
        Test comprehensive constraint validation scenarios.
        
        **Validates: Requirements 3.3**
        """
        # Test budget constraint validation
        budget_scenarios = [
            ("free_tier_only", "student_project"),
            ("low", "startup_mvp"),
            ("high", "enterprise_system")
        ]
        
        for budget, project_type in budget_scenarios:
            test_input = {
                "decision_domain": "compute",
                "project_type": project_type,
                "budget_constraint": budget,
                "traffic_pattern": "low",
                "team_skill_level": "beginner",
                "latency_sensitivity": "low",
                "operational_preference": "fully_managed",
                "growth_expectation": "stable"
            }
            
            response = requests.post(
                f"{self.backend_url}/api/analyze",
                json=test_input,
                headers={"Content-Type": "application/json"}
            )
            
            # Should succeed for compatible combinations
            assert response.status_code == 200, \
                f"Compatible combination {budget}/{project_type} failed"

    def _validate_complete_workflow_requirements(self, response, input_data):
        """Validate all workflow requirements are met."""
        # Requirement 2.3, 2.5: Should have 2-4 options
        assert 2 <= len(response["options"]) <= 4, \
            f"Should have 2-4 options, got {len(response['options'])}"
        
        # Requirement 4.1, 4.2: Each option should have complete analysis
        for i, option in enumerate(response["options"]):
            assert "service" in option, f"Option {i} missing service"
            assert "beginner_explanation" in option, f"Option {i} missing beginner explanation"
            assert "advanced_explanation" in option, f"Option {i} missing advanced explanation"
            assert "cost_breakdown" in option, f"Option {i} missing cost breakdown"
            assert "common_mistakes" in option, f"Option {i} missing common mistakes"
            assert "when_not_to_use" in option, f"Option {i} missing when not to use"
        
        # Requirement 5.1, 5.2: Comparison matrix should be complete
        comparison_matrix = response["comparison_matrix"]
        assert "dimensions" in comparison_matrix, "Missing comparison dimensions"
        assert "service_names" in comparison_matrix, "Missing service names"
        
        expected_dimensions = [
            "Cost Model", "Scalability", "Operational Complexity",
            "Performance Characteristics", "Reliability Model", "Skill Requirement"
        ]
        
        matrix_dimension_names = [dim["name"] for dim in comparison_matrix["dimensions"]]
        for expected_dim in expected_dimensions:
            assert expected_dim in matrix_dimension_names, \
                f"Missing comparison dimension: {expected_dim}"
        
        # Requirement 6.1, 6.2: Steering summary should provide guidance without winners
        steering_summary = response["steering_summary"]
        assert "conditional_guidance" in steering_summary, "Missing conditional guidance"
        
        # Check for conditional format in guidance
        guidance_text = str(steering_summary.get("conditional_guidance", ""))
        assert "if" in guidance_text.lower() or "when" in guidance_text.lower(), \
            "Guidance should use conditional format"
        
        # Requirement 1.1: Documentation sources should be provided
        assert "documentation_sources" in response, "Missing documentation sources"
        assert isinstance(response["documentation_sources"], list), \
            "Documentation sources should be a list"

    def _validate_compute_domain_requirements(self, response):
        """Validate compute domain specific requirements."""
        # All options should be compute-related services
        compute_services = ["ec2", "lambda", "fargate", "ecs", "eks", "lightsail", "batch"]
        
        for option in response["options"]:
            service_name = option["service"]["name"].lower()
            # Check if service name contains any compute-related keywords
            is_compute_related = any(compute_svc in service_name for compute_svc in compute_services)
            assert is_compute_related or "compute" in service_name.lower(), \
                f"Service {service_name} doesn't appear to be compute-related"

    def _validate_storage_domain_requirements(self, response):
        """Validate storage domain specific requirements."""
        # All options should be storage-related services
        storage_services = ["s3", "ebs", "efs", "fsx", "storage", "glacier"]
        
        for option in response["options"]:
            service_name = option["service"]["name"].lower()
            # Check if service name contains any storage-related keywords
            is_storage_related = any(storage_svc in service_name for storage_svc in storage_services)
            assert is_storage_related or "storage" in service_name.lower(), \
                f"Service {service_name} doesn't appear to be storage-related"

    def _validate_database_domain_requirements(self, response):
        """Validate database domain specific requirements."""
        # All options should be database-related services
        database_services = ["rds", "dynamodb", "aurora", "redshift", "documentdb", "neptune", "database"]
        
        for option in response["options"]:
            service_name = option["service"]["name"].lower()
            # Check if service name contains any database-related keywords
            is_database_related = any(db_svc in service_name for db_svc in database_services)
            assert is_database_related or "database" in service_name.lower(), \
                f"Service {service_name} doesn't appear to be database-related"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])