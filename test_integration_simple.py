"""
Simple Integration tests for AWS Decision Referee
Tests complete decision analysis workflows without server startup overhead.
"""

import pytest
import json
import sys
import os
from pathlib import Path

# Add backend to path for imports
backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

from app import app
from models import UserInput, DecisionDomain, ProjectType, BudgetLevel, TrafficPattern, SkillLevel, LatencyLevel, OperationalPreference, GrowthPattern


class TestSimpleIntegration:
    """Simple integration test suite using Flask test client."""
    
    @classmethod
    def setup_class(cls):
        """Set up test environment with Flask test client."""
        cls.app = app
        cls.app.config['TESTING'] = True
        cls.client = cls.app.test_client()
    
    def test_complete_decision_analysis_workflow(self):
        """
        Test complete decision analysis workflow end-to-end.
        
        **Validates: All requirements**
        """
        # Test valid input for compute domain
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
        
        # Make request to analyze endpoint
        response = self.client.post(
            '/api/analyze',
            data=json.dumps(valid_input),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        # Validate complete workflow requirements
        self._validate_complete_workflow_requirements(data, valid_input)

    def test_api_contract_validation(self):
        """
        Test API contract between frontend and backend.
        
        **Validates: Requirements 8.1, 8.2**
        """
        # Test health endpoint
        health_response = self.client.get('/api/health')
        assert health_response.status_code == 200
        health_data = health_response.get_json()
        
        # Validate health endpoint structure
        required_health_fields = ["status", "service", "version", "components"]
        for field in required_health_fields:
            assert field in health_data, f"Health endpoint missing field: {field}"
        
        # Test domains endpoint
        domains_response = self.client.get('/api/domains')
        assert domains_response.status_code == 200
        domains_data = domains_response.get_json()
        
        # Validate domains endpoint structure
        assert "domains" in domains_data
        assert "count" in domains_data
        assert isinstance(domains_data["domains"], list)
        
        # Test field values endpoint
        field_response = self.client.get('/api/field-values/project_type')
        assert field_response.status_code == 200
        field_data = field_response.get_json()
        
        # Validate field values structure
        assert "field_name" in field_data
        assert "values" in field_data
        assert isinstance(field_data["values"], list)

    def test_error_scenarios_and_edge_cases(self):
        """
        Test error scenarios and edge cases.
        
        **Validates: Requirements 3.3**
        """
        # Test malformed JSON
        malformed_response = self.client.post(
            '/api/analyze',
            data="invalid json",
            content_type='application/json'
        )
        assert malformed_response.status_code == 400
        
        # Test empty request
        empty_response = self.client.post(
            '/api/analyze',
            data=json.dumps({}),
            content_type='application/json'
        )
        assert empty_response.status_code == 400
        
        # Test missing required fields
        incomplete_input = {
            "decision_domain": "compute"
            # Missing other required fields
        }
        
        incomplete_response = self.client.post(
            '/api/analyze',
            data=json.dumps(incomplete_input),
            content_type='application/json'
        )
        assert incomplete_response.status_code == 400
        
        # Test invalid field values
        invalid_input = {
            "decision_domain": "invalid_domain",
            "project_type": "invalid_type",
            "budget_constraint": "invalid_budget",
            "traffic_pattern": "invalid_traffic",
            "team_skill_level": "invalid_skill",
            "latency_sensitivity": "invalid_latency",
            "operational_preference": "invalid_ops",
            "growth_expectation": "invalid_growth"
        }
        
        invalid_response = self.client.post(
            '/api/analyze',
            data=json.dumps(invalid_input),
            content_type='application/json'
        )
        assert invalid_response.status_code == 400

    def test_all_domains_workflow(self):
        """
        Test workflow across all supported domains.
        
        **Validates: Requirements 2.1, 2.3, 2.5**
        """
        # Get all available domains
        domains_response = self.client.get('/api/domains')
        assert domains_response.status_code == 200
        domains_data = domains_response.get_json()
        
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
            
            response = self.client.post(
                '/api/analyze',
                data=json.dumps(domain_input),
                content_type='application/json'
            )
            
            assert response.status_code == 200, f"Domain {domain['value']} failed"
            data = response.get_json()
            
            # Validate domain-specific requirements
            assert 2 <= len(data["options"]) <= 4, \
                f"Domain {domain['value']} returned {len(data['options'])} options"

    def test_deterministic_behavior(self):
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
            response = self.client.post(
                '/api/analyze',
                data=json.dumps(test_input),
                content_type='application/json'
            )
            assert response.status_code == 200
            responses.append(response.get_json())
        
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
                f"Response {i} has different services"

    def test_constraint_compatibility_validation(self):
        """
        Test constraint compatibility validation.
        
        **Validates: Requirements 3.3**
        """
        # Test compatible combinations
        compatible_scenarios = [
            {
                "decision_domain": "compute",
                "project_type": "student_project",
                "budget_constraint": "free_tier_only",
                "traffic_pattern": "low",
                "team_skill_level": "beginner",
                "latency_sensitivity": "low",
                "operational_preference": "fully_managed",
                "growth_expectation": "stable"
            },
            {
                "decision_domain": "storage",
                "project_type": "enterprise_system",
                "budget_constraint": "high",
                "traffic_pattern": "high",
                "team_skill_level": "advanced",
                "latency_sensitivity": "high",
                "operational_preference": "full_control_required",
                "growth_expectation": "rapid_growth"
            }
        ]
        
        for scenario in compatible_scenarios:
            response = self.client.post(
                '/api/analyze',
                data=json.dumps(scenario),
                content_type='application/json'
            )
            
            # Should succeed for compatible combinations
            assert response.status_code == 200, \
                f"Compatible scenario failed: {scenario['project_type']}/{scenario['budget_constraint']}"

    def _validate_complete_workflow_requirements(self, response, input_data):
        """Validate all workflow requirements are met."""
        # Requirement 2.3, 2.5: Should have 2-4 options
        assert 2 <= len(response["options"]) <= 4, \
            f"Should have 2-4 options, got {len(response['options'])}"
        
        # Requirement 4.1, 4.2: Each option should have complete analysis
        for i, option in enumerate(response["options"]):
            required_fields = [
                "service", "beginner_explanation", "advanced_explanation",
                "cost_breakdown", "common_mistakes", "when_not_to_use"
            ]
            for field in required_fields:
                assert field in option, f"Option {i} missing {field}"
        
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
        
        # Requirement 6.1, 6.2: Steering summary should provide guidance
        steering_summary = response["steering_summary"]
        assert "conditional_guidance" in steering_summary, "Missing conditional guidance"
        
        # Requirement 1.1: Documentation sources should be provided
        assert "documentation_sources" in response, "Missing documentation sources"
        assert isinstance(response["documentation_sources"], list), \
            "Documentation sources should be a list"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])