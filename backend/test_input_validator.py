"""
Property-based tests for Input Validator
Tests Property 6: Input Validation Enforcement
"""

import pytest
from hypothesis import given, strategies as st, assume, settings
from typing import Dict, Any

from input_validator import InputValidator, ValidationResult
from models import (
    DecisionDomain, ProjectType, BudgetLevel, TrafficPattern,
    SkillLevel, LatencyLevel, OperationalPreference, GrowthPattern
)


# Hypothesis strategies for generating test data
@st.composite
def valid_user_inputs_strategy(draw):
    """Generate valid user input dictionaries."""
    return {
        'decision_domain': draw(st.sampled_from([domain.value for domain in DecisionDomain])),
        'project_type': draw(st.sampled_from([pt.value for pt in ProjectType])),
        'budget_constraint': draw(st.sampled_from([bl.value for bl in BudgetLevel])),
        'traffic_pattern': draw(st.sampled_from([tp.value for tp in TrafficPattern])),
        'team_skill_level': draw(st.sampled_from([sl.value for sl in SkillLevel])),
        'latency_sensitivity': draw(st.sampled_from([ll.value for ll in LatencyLevel])),
        'operational_preference': draw(st.sampled_from([op.value for op in OperationalPreference])),
        'growth_expectation': draw(st.sampled_from([gp.value for gp in GrowthPattern]))
    }


@st.composite
def invalid_user_inputs_strategy(draw):
    """Generate invalid user input dictionaries."""
    # Start with valid inputs
    inputs = {
        'decision_domain': draw(st.sampled_from([domain.value for domain in DecisionDomain])),
        'project_type': draw(st.sampled_from([pt.value for pt in ProjectType])),
        'budget_constraint': draw(st.sampled_from([bl.value for bl in BudgetLevel])),
        'traffic_pattern': draw(st.sampled_from([tp.value for tp in TrafficPattern])),
        'team_skill_level': draw(st.sampled_from([sl.value for sl in SkillLevel])),
        'latency_sensitivity': draw(st.sampled_from([ll.value for ll in LatencyLevel])),
        'operational_preference': draw(st.sampled_from([op.value for op in OperationalPreference])),
        'growth_expectation': draw(st.sampled_from([gp.value for gp in GrowthPattern]))
    }
    
    # Introduce various types of invalidity
    invalidation_type = draw(st.sampled_from([
        'missing_field', 'null_value', 'empty_string', 'invalid_enum_value'
    ]))
    
    field_to_invalidate = draw(st.sampled_from(list(inputs.keys())))
    
    if invalidation_type == 'missing_field':
        del inputs[field_to_invalidate]
    elif invalidation_type == 'null_value':
        inputs[field_to_invalidate] = None
    elif invalidation_type == 'empty_string':
        inputs[field_to_invalidate] = ''
    elif invalidation_type == 'invalid_enum_value':
        inputs[field_to_invalidate] = draw(st.text().filter(
            lambda x: x not in [e.value for e in DecisionDomain] + 
                     [e.value for e in ProjectType] + 
                     [e.value for e in BudgetLevel] + 
                     [e.value for e in TrafficPattern] + 
                     [e.value for e in SkillLevel] + 
                     [e.value for e in LatencyLevel] + 
                     [e.value for e in OperationalPreference] + 
                     [e.value for e in GrowthPattern]
        ))
    
    return inputs


@st.composite
def incompatible_inputs_strategy(draw):
    """Generate inputs with known incompatible combinations."""
    incompatible_combinations = [
        {'budget_constraint': 'free_tier_only', 'traffic_pattern': 'high'},
        {'budget_constraint': 'free_tier_only', 'traffic_pattern': 'global'},
        {'team_skill_level': 'beginner', 'operational_preference': 'full_control_required'},
        {'project_type': 'student_project', 'budget_constraint': 'high'},
        {'latency_sensitivity': 'high', 'budget_constraint': 'free_tier_only'}
    ]
    
    # Choose one incompatible combination
    chosen_combination = draw(st.sampled_from(incompatible_combinations))
    
    # Start with valid inputs
    inputs = {
        'decision_domain': draw(st.sampled_from([domain.value for domain in DecisionDomain])),
        'project_type': draw(st.sampled_from([pt.value for pt in ProjectType])),
        'budget_constraint': draw(st.sampled_from([bl.value for bl in BudgetLevel])),
        'traffic_pattern': draw(st.sampled_from([tp.value for tp in TrafficPattern])),
        'team_skill_level': draw(st.sampled_from([sl.value for sl in SkillLevel])),
        'latency_sensitivity': draw(st.sampled_from([ll.value for ll in LatencyLevel])),
        'operational_preference': draw(st.sampled_from([op.value for op in OperationalPreference])),
        'growth_expectation': draw(st.sampled_from([gp.value for gp in GrowthPattern]))
    }
    
    # Override with incompatible combination
    inputs.update(chosen_combination)
    
    return inputs


class TestInputValidationEnforcement:
    """
    Feature: aws-decision-referee, Property 6: Input Validation Enforcement
    Validates: Requirements 3.3
    """

    def setup_method(self):
        """Set up test fixtures."""
        self.validator = InputValidator()

    @given(valid_user_inputs_strategy())
    @settings(max_examples=20)
    def test_valid_inputs_pass_validation(self, valid_inputs):
        """
        Property 6: Input Validation Enforcement
        For any valid input combination, the validation should pass without errors.
        """
        # Feature: aws-decision-referee, Property 6: Input Validation Enforcement
        result = self.validator.validate_inputs(valid_inputs)
        
        # Valid inputs should pass validation
        assert result.is_valid, (
            f"Valid inputs should pass validation. Errors: {result.errors}"
        )
        
        # Should have no validation errors
        assert len(result.errors) == 0, (
            f"Valid inputs should have no errors. Got: {result.errors}"
        )

    @given(invalid_user_inputs_strategy())
    @settings(max_examples=25)
    def test_invalid_inputs_fail_validation(self, invalid_inputs):
        """
        Property 6: Input Validation Enforcement
        For any invalid input combination, the validation should fail with appropriate errors.
        """
        # Feature: aws-decision-referee, Property 6: Input Validation Enforcement
        result = self.validator.validate_inputs(invalid_inputs)
        
        # Invalid inputs should fail validation
        assert not result.is_valid, (
            f"Invalid inputs should fail validation. Input: {invalid_inputs}"
        )
        
        # Should have at least one validation error
        assert len(result.errors) > 0, (
            f"Invalid inputs should have errors. Input: {invalid_inputs}"
        )
        
        # Each error should have required fields
        for error in result.errors:
            assert hasattr(error, 'field'), "Error should have field attribute"
            assert hasattr(error, 'message'), "Error should have message attribute"
            assert hasattr(error, 'error_code'), "Error should have error_code attribute"
            assert error.field is not None, "Error field should not be None"
            assert error.message is not None, "Error message should not be None"
            assert error.error_code is not None, "Error code should not be None"

    @given(incompatible_inputs_strategy())
    @settings(max_examples=15)
    def test_incompatible_combinations_generate_warnings(self, incompatible_inputs):
        """
        Property 6 Extension: Incompatible constraint combinations should generate warnings.
        """
        # Feature: aws-decision-referee, Property 6: Input Validation Enforcement
        result = self.validator.validate_inputs(incompatible_inputs)
        
        # Incompatible combinations should still be valid (just warned)
        assert result.is_valid, (
            f"Incompatible combinations should be valid with warnings. Input: {incompatible_inputs}"
        )
        
        # Should have at least one warning
        assert len(result.warnings) > 0, (
            f"Incompatible combinations should generate warnings. Input: {incompatible_inputs}"
        )
        
        # Each warning should have required fields
        for warning in result.warnings:
            assert hasattr(warning, 'field'), "Warning should have field attribute"
            assert hasattr(warning, 'message'), "Warning should have message attribute"
            assert hasattr(warning, 'error_code'), "Warning should have error_code attribute"

    @given(st.sampled_from([
        'decision_domain', 'project_type', 'budget_constraint', 'traffic_pattern',
        'team_skill_level', 'latency_sensitivity', 'operational_preference', 'growth_expectation'
    ]))
    @settings(max_examples=8)
    def test_missing_required_fields_rejected(self, field_name):
        """
        Property 6 Extension: Inputs missing required fields should be rejected.
        """
        # Create valid inputs but remove the specified field
        valid_inputs = {
            'decision_domain': 'compute',
            'project_type': 'startup_mvp',
            'budget_constraint': 'medium',
            'traffic_pattern': 'medium',
            'team_skill_level': 'intermediate',
            'latency_sensitivity': 'medium',
            'operational_preference': 'some_operations_ok',
            'growth_expectation': 'stable'
        }
        
        # Remove the field
        if field_name in valid_inputs:
            del valid_inputs[field_name]
        
        # Feature: aws-decision-referee, Property 6: Input Validation Enforcement
        result = self.validator.validate_inputs(valid_inputs)
        
        # Should fail validation
        assert not result.is_valid, (
            f"Inputs missing required field '{field_name}' should fail validation"
        )
        
        # Should have error for missing field
        missing_field_errors = [
            error for error in result.errors 
            if error.field == field_name and error.error_code == 'MISSING_FIELD'
        ]
        assert len(missing_field_errors) > 0, (
            f"Should have MISSING_FIELD error for field '{field_name}'"
        )

    def test_structured_error_response_format(self):
        """
        Property 6 Extension: Structured error responses should have consistent format.
        """
        # Test with invalid inputs
        invalid_inputs = {'decision_domain': 'invalid_domain'}
        
        result = self.validator.validate_inputs(invalid_inputs)
        error_response = self.validator.get_structured_error_response(result)
        
        # Should have required top-level fields
        assert 'valid' in error_response
        assert 'errors' in error_response
        assert 'warnings' in error_response
        
        # Should indicate invalid
        assert error_response['valid'] is False
        
        # Should have errors
        assert len(error_response['errors']) > 0
        
        # Each error should have required fields
        for error in error_response['errors']:
            assert 'field' in error
            assert 'message' in error
            assert 'code' in error

    @given(st.sampled_from([
        'decision_domain', 'project_type', 'budget_constraint', 'traffic_pattern',
        'team_skill_level', 'latency_sensitivity', 'operational_preference', 'growth_expectation'
    ]))
    @settings(max_examples=8)
    def test_get_valid_values_for_field(self, field_name):
        """
        Property 6 Extension: Should return valid values for recognized fields.
        """
        # Feature: aws-decision-referee, Property 6: Input Validation Enforcement
        valid_values = self.validator.get_valid_values_for_field(field_name)
        
        # Should return a list of valid values
        assert valid_values is not None, f"Should return valid values for field '{field_name}'"
        assert isinstance(valid_values, list), f"Valid values should be a list for field '{field_name}'"
        assert len(valid_values) > 0, f"Should have at least one valid value for field '{field_name}'"
        
        # All values should be strings
        for value in valid_values:
            assert isinstance(value, str), f"All valid values should be strings for field '{field_name}'"
            assert len(value.strip()) > 0, f"Valid values should not be empty for field '{field_name}'"

    def test_get_valid_values_for_unknown_field(self):
        """
        Property 6 Extension: Should return None for unrecognized fields.
        """
        # Feature: aws-decision-referee, Property 6: Input Validation Enforcement
        valid_values = self.validator.get_valid_values_for_field('unknown_field')
        
        # Should return None for unknown fields
        assert valid_values is None, "Should return None for unknown fields"

    @given(valid_user_inputs_strategy())
    @settings(max_examples=10)
    def test_validation_is_deterministic(self, valid_inputs):
        """
        Property 6 Extension: Validation should be deterministic (same inputs = same results).
        """
        # Feature: aws-decision-referee, Property 6: Input Validation Enforcement
        result1 = self.validator.validate_inputs(valid_inputs)
        result2 = self.validator.validate_inputs(valid_inputs)
        
        # Results should be identical
        assert result1.is_valid == result2.is_valid, "Validation results should be deterministic"
        assert len(result1.errors) == len(result2.errors), "Error counts should be deterministic"
        assert len(result1.warnings) == len(result2.warnings), "Warning counts should be deterministic"
        
        # Error messages should be the same
        for i, (error1, error2) in enumerate(zip(result1.errors, result2.errors)):
            assert error1.field == error2.field, f"Error {i} field should be deterministic"
            assert error1.message == error2.message, f"Error {i} message should be deterministic"
            assert error1.error_code == error2.error_code, f"Error {i} code should be deterministic"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])