"""
Input validation system for AWS Decision Referee
Validates dropdown selections and constraint compatibility.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum

from models import (
    DecisionDomain, ProjectType, BudgetLevel, TrafficPattern,
    SkillLevel, LatencyLevel, OperationalPreference, GrowthPattern
)


@dataclass
class ValidationError:
    """Represents a validation error with field and message."""
    field: str
    message: str
    error_code: str


@dataclass
class ValidationResult:
    """Result of input validation."""
    is_valid: bool
    errors: List[ValidationError]
    warnings: List[ValidationError]


class InputValidator:
    """
    Input validation system for AWS Decision Referee.
    Validates dropdown selections against predefined constraints and checks compatibility.
    """

    def __init__(self):
        """Initialize the input validator with validation rules."""
        self._required_fields = {
            'decision_domain', 'project_type', 'budget_constraint', 'traffic_pattern',
            'team_skill_level', 'latency_sensitivity', 'operational_preference', 'growth_expectation'
        }
        
        self._enum_mappings = {
            'decision_domain': DecisionDomain,
            'project_type': ProjectType,
            'budget_constraint': BudgetLevel,
            'traffic_pattern': TrafficPattern,
            'team_skill_level': SkillLevel,
            'latency_sensitivity': LatencyLevel,
            'operational_preference': OperationalPreference,
            'growth_expectation': GrowthPattern
        }
        
        # Define incompatible constraint combinations
        self._incompatible_combinations = [
            {
                'condition': {'budget_constraint': 'free_tier_only', 'traffic_pattern': 'high'},
                'message': 'Free tier resources cannot handle high traffic patterns',
                'error_code': 'BUDGET_TRAFFIC_MISMATCH'
            },
            {
                'condition': {'budget_constraint': 'free_tier_only', 'traffic_pattern': 'global'},
                'message': 'Free tier resources have limited global availability',
                'error_code': 'BUDGET_GLOBAL_MISMATCH'
            },
            {
                'condition': {'team_skill_level': 'beginner', 'operational_preference': 'full_control_required'},
                'message': 'Beginner teams may struggle with full control requirements',
                'error_code': 'SKILL_CONTROL_MISMATCH'
            },
            {
                'condition': {'project_type': 'student_project', 'budget_constraint': 'high'},
                'message': 'Student projects typically have budget constraints',
                'error_code': 'PROJECT_BUDGET_MISMATCH'
            },
            {
                'condition': {'latency_sensitivity': 'high', 'budget_constraint': 'free_tier_only'},
                'message': 'High latency sensitivity requires premium services beyond free tier',
                'error_code': 'LATENCY_BUDGET_MISMATCH'
            }
        ]

    def validate_inputs(self, user_inputs: Dict[str, Any]) -> ValidationResult:
        """
        Validate user inputs against predefined constraints.
        
        Args:
            user_inputs: Dictionary containing user input parameters
            
        Returns:
            ValidationResult with validation status and any errors/warnings
        """
        errors = []
        warnings = []

        # Check for missing required fields
        missing_fields = self._check_required_fields(user_inputs)
        errors.extend(missing_fields)

        # Validate dropdown selections against enum values
        enum_errors = self._validate_enum_values(user_inputs)
        errors.extend(enum_errors)

        # Check constraint compatibility
        compatibility_issues = self._check_constraint_compatibility(user_inputs)
        warnings.extend(compatibility_issues)

        # Validate specific field constraints
        field_errors = self._validate_field_constraints(user_inputs)
        errors.extend(field_errors)

        return ValidationResult(
            is_valid=len(errors) == 0,
            errors=errors,
            warnings=warnings
        )

    def _check_required_fields(self, user_inputs: Dict[str, Any]) -> List[ValidationError]:
        """Check that all required fields are present and not None/empty."""
        errors = []
        
        for field in self._required_fields:
            if field not in user_inputs:
                errors.append(ValidationError(
                    field=field,
                    message=f"Required field '{field}' is missing",
                    error_code='MISSING_FIELD'
                ))
            elif user_inputs[field] is None:
                errors.append(ValidationError(
                    field=field,
                    message=f"Required field '{field}' cannot be null",
                    error_code='NULL_FIELD'
                ))
            elif isinstance(user_inputs[field], str) and not user_inputs[field].strip():
                errors.append(ValidationError(
                    field=field,
                    message=f"Required field '{field}' cannot be empty",
                    error_code='EMPTY_FIELD'
                ))
        
        return errors

    def _validate_enum_values(self, user_inputs: Dict[str, Any]) -> List[ValidationError]:
        """Validate that dropdown selections match valid enum values."""
        errors = []
        
        for field, enum_class in self._enum_mappings.items():
            if field in user_inputs and user_inputs[field] is not None:
                value = user_inputs[field]
                
                # Get valid enum values
                valid_values = [e.value for e in enum_class]
                
                if value not in valid_values:
                    errors.append(ValidationError(
                        field=field,
                        message=f"Invalid value '{value}' for field '{field}'. Valid values are: {valid_values}",
                        error_code='INVALID_ENUM_VALUE'
                    ))
        
        return errors

    def _check_constraint_compatibility(self, user_inputs: Dict[str, Any]) -> List[ValidationError]:
        """Check for incompatible constraint combinations."""
        warnings = []
        
        for incompatible in self._incompatible_combinations:
            condition = incompatible['condition']
            
            # Check if all conditions in the incompatible combination are met
            condition_met = True
            for field, expected_value in condition.items():
                if field not in user_inputs or user_inputs[field] != expected_value:
                    condition_met = False
                    break
            
            if condition_met:
                # Find the primary field for the warning (first field in condition)
                primary_field = list(condition.keys())[0]
                warnings.append(ValidationError(
                    field=primary_field,
                    message=incompatible['message'],
                    error_code=incompatible['error_code']
                ))
        
        return warnings

    def _validate_field_constraints(self, user_inputs: Dict[str, Any]) -> List[ValidationError]:
        """Validate specific field constraints beyond enum validation."""
        errors = []
        
        # Validate decision domain has associated services
        if 'decision_domain' in user_inputs:
            domain_value = user_inputs['decision_domain']
            if domain_value:
                try:
                    domain = DecisionDomain(domain_value)
                    # This validation would require DocumentationMapper, 
                    # but we'll keep it simple for now
                except ValueError:
                    # Already handled by enum validation
                    pass

        # Additional field-specific validations can be added here
        
        return errors

    def get_structured_error_response(self, validation_result: ValidationResult) -> Dict[str, Any]:
        """
        Generate structured error response for invalid inputs.
        
        Args:
            validation_result: Result from validate_inputs
            
        Returns:
            Structured error response dictionary
        """
        if validation_result.is_valid:
            return {
                'valid': True,
                'errors': [],
                'warnings': [
                    {
                        'field': warning.field,
                        'message': warning.message,
                        'code': warning.error_code
                    }
                    for warning in validation_result.warnings
                ]
            }
        
        return {
            'valid': False,
            'errors': [
                {
                    'field': error.field,
                    'message': error.message,
                    'code': error.error_code
                }
                for error in validation_result.errors
            ],
            'warnings': [
                {
                    'field': warning.field,
                    'message': warning.message,
                    'code': warning.error_code
                }
                for warning in validation_result.warnings
            ]
        }

    def get_valid_values_for_field(self, field_name: str) -> Optional[List[str]]:
        """
        Get valid values for a specific field.
        
        Args:
            field_name: Name of the field to get valid values for
            
        Returns:
            List of valid values or None if field is not recognized
        """
        if field_name in self._enum_mappings:
            enum_class = self._enum_mappings[field_name]
            return [e.value for e in enum_class]
        
        return None

    def is_combination_recommended(self, user_inputs: Dict[str, Any]) -> bool:
        """
        Check if the input combination is recommended (no warnings).
        
        Args:
            user_inputs: Dictionary containing user input parameters
            
        Returns:
            True if combination is recommended, False if there are warnings
        """
        validation_result = self.validate_inputs(user_inputs)
        return validation_result.is_valid and len(validation_result.warnings) == 0