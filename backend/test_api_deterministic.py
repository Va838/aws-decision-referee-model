"""
Property-based tests for API deterministic behavior.
Tests that identical inputs produce identical outputs across multiple requests.

Feature: aws-decision-referee, Property 11: Deterministic Behavior
Validates: Requirements 8.2, 8.3
"""

import pytest
import json
from hypothesis import given, strategies as st, settings, HealthCheck
from app import app
from models import DecisionDomain, ProjectType, BudgetLevel, TrafficPattern, SkillLevel, LatencyLevel, OperationalPreference, GrowthPattern


def valid_user_inputs_strategy():
    """Generate valid user input combinations for testing."""
    return st.fixed_dictionaries({
        'decision_domain': st.sampled_from([domain.value for domain in DecisionDomain]),
        'project_type': st.sampled_from([project.value for project in ProjectType]),
        'budget_constraint': st.sampled_from([budget.value for budget in BudgetLevel]),
        'traffic_pattern': st.sampled_from([traffic.value for traffic in TrafficPattern]),
        'team_skill_level': st.sampled_from([skill.value for skill in SkillLevel]),
        'latency_sensitivity': st.sampled_from([latency.value for latency in LatencyLevel]),
        'operational_preference': st.sampled_from([ops.value for ops in OperationalPreference]),
        'growth_expectation': st.sampled_from([growth.value for growth in GrowthPattern])
    })


class TestAPIDeterministicBehavior:
    """Test suite for API deterministic behavior properties."""

    @given(valid_user_inputs_strategy())
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_analyze_endpoint_deterministic_behavior(self, user_inputs):
        """
        Property 11: Deterministic Behavior
        For any identical input combination, the system should produce identical outputs 
        across multiple requests, ensuring consistent and reproducible recommendations.
        
        **Validates: Requirements 8.2, 8.3**
        """
        app.config['TESTING'] = True
        
        # Make the same request multiple times
        responses = []
        
        with app.test_client() as client:
            for _ in range(3):  # Test 3 identical requests
                response = client.post('/api/analyze',
                                     data=json.dumps(user_inputs),
                                     content_type='application/json')
                
                # Ensure the request was successful
                assert response.status_code == 200, f"Request failed with status {response.status_code}: {response.get_json()}"
                
                response_data = response.get_json()
                responses.append(response_data)
        
        # Verify all responses are identical (excluding request_id which should be unique)
        first_response = responses[0]
        
        for i, response in enumerate(responses[1:], 1):
            # Compare all fields except request_id
            self._assert_responses_identical_except_request_id(first_response, response, i)
    
    def _assert_responses_identical_except_request_id(self, response1, response2, response_index):
        """
        Assert that two responses are identical except for the request_id field.
        
        Args:
            response1: First response to compare
            response2: Second response to compare  
            response_index: Index of second response for error messages
        """
        # Check that request_ids are different (they should be unique)
        assert response1['request_id'] != response2['request_id'], \
            f"Request IDs should be unique but both responses have: {response1['request_id']}"
        
        # Compare options (should be identical)
        assert len(response1['options']) == len(response2['options']), \
            f"Response {response_index} has different number of options: {len(response1['options'])} vs {len(response2['options'])}"
        
        for i, (opt1, opt2) in enumerate(zip(response1['options'], response2['options'])):
            self._assert_options_identical(opt1, opt2, i, response_index)
        
        # Compare comparison matrix (should be identical)
        self._assert_comparison_matrices_identical(
            response1['comparison_matrix'], 
            response2['comparison_matrix'], 
            response_index
        )
        
        # Compare steering summary (should be identical)
        self._assert_steering_summaries_identical(
            response1['steering_summary'], 
            response2['steering_summary'], 
            response_index
        )
        
        # Compare documentation sources (should be identical)
        assert response1['documentation_sources'] == response2['documentation_sources'], \
            f"Response {response_index} has different documentation sources"
        
        # Compare metadata (excluding timestamp if present)
        metadata1 = response1.get('metadata', {})
        metadata2 = response2.get('metadata', {})
        
        assert metadata1.get('option_count') == metadata2.get('option_count'), \
            f"Response {response_index} has different option count in metadata"
    
    def _assert_options_identical(self, option1, option2, option_index, response_index):
        """Assert that two option objects are identical."""
        # Compare service information
        assert option1['service'] == option2['service'], \
            f"Response {response_index}, Option {option_index}: Service information differs"
        
        # Compare suitability score
        assert option1['suitability_score'] == option2['suitability_score'], \
            f"Response {response_index}, Option {option_index}: Suitability scores differ"
        
        # Compare cost breakdown
        assert option1['cost_breakdown'] == option2['cost_breakdown'], \
            f"Response {response_index}, Option {option_index}: Cost breakdowns differ"
        
        # Compare common mistakes
        assert option1['common_mistakes'] == option2['common_mistakes'], \
            f"Response {response_index}, Option {option_index}: Common mistakes differ"
        
        # Compare when not to use
        assert option1['when_not_to_use'] == option2['when_not_to_use'], \
            f"Response {response_index}, Option {option_index}: When not to use differs"
        
        # Compare explanations
        assert option1['beginner_explanation'] == option2['beginner_explanation'], \
            f"Response {response_index}, Option {option_index}: Beginner explanations differ"
        
        assert option1['advanced_explanation'] == option2['advanced_explanation'], \
            f"Response {response_index}, Option {option_index}: Advanced explanations differ"

    def _assert_comparison_matrices_identical(self, matrix1, matrix2, response_index):
        """Assert that two comparison matrices are identical."""
        assert matrix1['service_names'] == matrix2['service_names'], \
            f"Response {response_index}: Comparison matrix service names differ"
        
        assert len(matrix1['dimensions']) == len(matrix2['dimensions']), \
            f"Response {response_index}: Comparison matrix dimensions count differs"
        
        for i, (dim1, dim2) in enumerate(zip(matrix1['dimensions'], matrix2['dimensions'])):
            assert dim1['name'] == dim2['name'], \
                f"Response {response_index}, Dimension {i}: Names differ"
            
            assert dim1['values'] == dim2['values'], \
                f"Response {response_index}, Dimension {i}: Values differ"
    
    def _assert_steering_summaries_identical(self, summary1, summary2, response_index):
        """Assert that two steering summaries are identical."""
        assert summary1['conditional_guidance'] == summary2['conditional_guidance'], \
            f"Response {response_index}: Conditional guidance differs"
        
        assert summary1['decision_principles'] == summary2['decision_principles'], \
            f"Response {response_index}: Decision principles differ"
        
        assert summary1['trade_off_highlights'] == summary2['trade_off_highlights'], \
            f"Response {response_index}: Trade-off highlights differ"

    @given(valid_user_inputs_strategy())
    @settings(max_examples=50)
    def test_health_endpoint_deterministic(self, user_inputs):
        """
        Test that health endpoint returns consistent results.
        
        **Validates: Requirements 8.2**
        """
        app.config['TESTING'] = True
        
        # Make multiple health check requests
        responses = []
        
        with app.test_client() as client:
            for _ in range(3):
                response = client.get('/api/health')
                assert response.status_code == 200
                responses.append(response.get_json())
        
        # All health responses should be identical
        first_response = responses[0]
        for i, response in enumerate(responses[1:], 1):
            assert response == first_response, \
                f"Health response {i} differs from first response"

    @given(valid_user_inputs_strategy())
    @settings(max_examples=50)
    def test_domains_endpoint_deterministic(self, user_inputs):
        """
        Test that domains endpoint returns consistent results.
        
        **Validates: Requirements 8.2**
        """
        app.config['TESTING'] = True
        
        # Make multiple domains requests
        responses = []
        
        with app.test_client() as client:
            for _ in range(3):
                response = client.get('/api/domains')
                assert response.status_code == 200
                responses.append(response.get_json())
        
        # All domains responses should be identical
        first_response = responses[0]
        for i, response in enumerate(responses[1:], 1):
            assert response == first_response, \
                f"Domains response {i} differs from first response"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])