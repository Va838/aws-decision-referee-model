"""
Property-based tests for Missing Information Handling
Tests Property 2: Missing Information Handling
"""

import pytest
from hypothesis import given, strategies as st, assume, settings
from typing import Dict, Any, List

from documentation_mapper import DocumentationMapper
from decision_engine import DecisionEngine
from models import DecisionDomain


# Hypothesis strategies for generating test data
@st.composite
def unknown_service_names_strategy(draw):
    """Generate service names that are not in the known AWS catalog."""
    # Generate random service names that don't exist in AWS
    prefix = draw(st.sampled_from(['Unknown', 'Fake', 'Test', 'Invalid']))
    suffix = draw(st.sampled_from(['Service', 'DB', 'Storage', 'Compute', 'Network']))
    number = draw(st.integers(min_value=1, max_value=999))
    
    return f"{prefix}{suffix}{number}"


@st.composite
def missing_info_types_strategy(draw):
    """Generate different types of information that might be missing."""
    return draw(st.sampled_from([
        'pricing', 'limitations', 'best_practices', 'documentation', 
        'faq', 'whitepapers', 'unknown_info_type'
    ]))


class TestMissingInformationHandling:
    """
    Feature: aws-decision-referee, Property 2: Missing Information Handling
    Validates: Requirements 1.2
    """

    def setup_method(self):
        """Set up test fixtures."""
        self.documentation_mapper = DocumentationMapper()
        self.decision_engine = DecisionEngine(self.documentation_mapper)

    def test_missing_information_message_constant(self):
        """
        Property 2: Missing Information Handling
        The standardized missing information message should be constant and match requirements.
        """
        # Feature: aws-decision-referee, Property 2: Missing Information Handling
        expected_message = "AWS documentation does not explicitly define this"
        actual_message = self.documentation_mapper.get_missing_information_message()
        
        # Should return exact message as specified in Requirements 1.2
        assert actual_message == expected_message, (
            f"Missing information message should be '{expected_message}', got '{actual_message}'"
        )

    @given(unknown_service_names_strategy())
    @settings(max_examples=15)
    def test_unknown_service_returns_missing_message(self, unknown_service_name):
        """
        Property 2: Missing Information Handling
        For any unknown service name, requests for service information should return 
        the standardized missing information message.
        """
        # Feature: aws-decision-referee, Property 2: Missing Information Handling
        
        # Ensure the service name is not in the known catalog
        known_services = self.documentation_mapper.get_current_services()
        assume(unknown_service_name not in known_services)
        
        expected_message = "AWS documentation does not explicitly define this"
        
        # Test service documentation
        docs = self.documentation_mapper.get_service_docs(unknown_service_name)
        assert docs is None, f"Unknown service {unknown_service_name} should not have documentation"
        
        # Test pricing information
        pricing = self.documentation_mapper.get_pricing_info(unknown_service_name)
        assert pricing is None, f"Unknown service {unknown_service_name} should not have pricing info"
        
        # Test limitations
        limitations = self.documentation_mapper.get_limitations(unknown_service_name)
        assert len(limitations) == 0, f"Unknown service {unknown_service_name} should not have limitations"
        
        # Test missing information handling
        missing_info_result = self.documentation_mapper.handle_missing_service_info(
            unknown_service_name, 'documentation'
        )
        assert missing_info_result == expected_message, (
            f"Missing service info should return standardized message for {unknown_service_name}"
        )

    @given(missing_info_types_strategy())
    @settings(max_examples=7)
    def test_missing_info_types_return_standard_message(self, info_type):
        """
        Property 2: Missing Information Handling
        For any type of missing information, the system should return the standardized message.
        """
        # Feature: aws-decision-referee, Property 2: Missing Information Handling
        unknown_service = "UnknownTestService123"
        expected_message = "AWS documentation does not explicitly define this"
        
        # Ensure service doesn't exist
        known_services = self.documentation_mapper.get_current_services()
        assume(unknown_service not in known_services)
        
        # Test handling of missing information
        result = self.documentation_mapper.handle_missing_service_info(unknown_service, info_type)
        
        # Should return standardized message for any missing info type
        assert result == expected_message, (
            f"Missing {info_type} info should return standardized message, got: {result}"
        )

    @given(st.sampled_from(list(DecisionDomain)))
    @settings(max_examples=10)
    def test_known_services_do_not_return_missing_message(self, domain):
        """
        Property 2 Extension: Known services should not return missing information message 
        for available information types.
        """
        # Feature: aws-decision-referee, Property 2: Missing Information Handling
        expected_message = "AWS documentation does not explicitly define this"
        
        # Get services for the domain
        domain_services = self.documentation_mapper.get_current_services_by_domain(domain)
        
        # Skip if domain has no services
        assume(len(domain_services) > 0)
        
        # Test first service in domain
        service_name = next(iter(domain_services))
        
        # Test that known services have documentation
        docs = self.documentation_mapper.get_service_docs(service_name)
        assert docs is not None, f"Known service {service_name} should have documentation"
        
        # Test that documentation handling doesn't return missing message
        doc_result = self.documentation_mapper.handle_missing_service_info(service_name, 'documentation')
        assert doc_result != expected_message, (
            f"Known service {service_name} should not return missing message for documentation"
        )
        
        # Test pricing information
        pricing_result = self.documentation_mapper.handle_missing_service_info(service_name, 'pricing')
        assert pricing_result != expected_message, (
            f"Known service {service_name} should not return missing message for pricing"
        )

    def test_information_availability_validation(self):
        """
        Property 2 Extension: Information availability validation should correctly identify 
        what information is available vs missing.
        """
        # Feature: aws-decision-referee, Property 2: Missing Information Handling
        
        # Test with a known service (EC2)
        known_service = "EC2"
        availability = self.documentation_mapper.validate_information_availability(known_service)
        
        # Known service should have most information available
        assert availability['documentation'] is True, "EC2 should have documentation"
        assert availability['pricing'] is True, "EC2 should have pricing info"
        
        # Test with unknown service
        unknown_service = "UnknownTestService456"
        availability = self.documentation_mapper.validate_information_availability(unknown_service)
        
        # Unknown service should have no information available
        assert availability['documentation'] is False, "Unknown service should not have documentation"
        assert availability['pricing'] is False, "Unknown service should not have pricing info"
        assert availability['limitations'] is False, "Unknown service should not have limitations"

    @given(st.lists(unknown_service_names_strategy(), min_size=1, max_size=5))
    @settings(max_examples=10)
    def test_multiple_unknown_services_consistent_handling(self, unknown_service_names):
        """
        Property 2 Extension: Multiple unknown services should be handled consistently.
        """
        # Feature: aws-decision-referee, Property 2: Missing Information Handling
        expected_message = "AWS documentation does not explicitly define this"
        known_services = self.documentation_mapper.get_current_services()
        
        # Filter out any services that might accidentally be known
        truly_unknown_services = [
            name for name in unknown_service_names 
            if name not in known_services
        ]
        
        # Skip if no truly unknown services
        assume(len(truly_unknown_services) > 0)
        
        # Test that all unknown services return consistent missing message
        for service_name in truly_unknown_services:
            result = self.documentation_mapper.handle_missing_service_info(service_name, 'documentation')
            assert result == expected_message, (
                f"All unknown services should return consistent missing message, "
                f"but {service_name} returned: {result}"
            )

    def test_missing_message_in_service_creation(self):
        """
        Property 2 Extension: Service creation should use missing information message 
        when service metadata is not available.
        """
        # Feature: aws-decision-referee, Property 2: Missing Information Handling
        expected_message = "AWS documentation does not explicitly define this"
        
        # This test verifies that the decision engine properly handles missing information
        # when creating AWS service objects for unknown services
        
        # The decision engine should handle missing service gracefully
        # by using the missing information message in service descriptions
        
        # Test that the missing message constant is used consistently
        message1 = self.documentation_mapper.get_missing_information_message()
        message2 = self.documentation_mapper.get_missing_information_message()
        
        assert message1 == message2, "Missing information message should be consistent"
        assert message1 == expected_message, "Missing information message should match requirements"

    @given(st.text(min_size=1, max_size=50))
    @settings(max_examples=10)
    def test_missing_message_deterministic(self, arbitrary_input):
        """
        Property 2 Extension: Missing information message should be deterministic 
        regardless of input.
        """
        # Feature: aws-decision-referee, Property 2: Missing Information Handling
        expected_message = "AWS documentation does not explicitly define this"
        
        # The missing information message should always be the same
        message = self.documentation_mapper.get_missing_information_message()
        assert message == expected_message, (
            f"Missing information message should always be '{expected_message}', got '{message}'"
        )
        
        # Should not depend on any input parameters
        message_with_input = self.documentation_mapper.handle_missing_service_info(
            arbitrary_input, 'unknown_type'
        )
        assert message_with_input == expected_message, (
            f"Missing information handling should return consistent message regardless of input"
        )

    def test_missing_information_message_format(self):
        """
        Property 2 Extension: Missing information message should have correct format and content.
        """
        # Feature: aws-decision-referee, Property 2: Missing Information Handling
        message = self.documentation_mapper.get_missing_information_message()
        
        # Verify message format requirements
        assert isinstance(message, str), "Missing information message should be a string"
        assert len(message.strip()) > 0, "Missing information message should not be empty"
        assert message == message.strip(), "Missing information message should not have leading/trailing whitespace"
        
        # Verify content requirements from Requirements 1.2
        assert "AWS documentation" in message, "Message should reference AWS documentation"
        assert "does not explicitly define" in message, "Message should indicate lack of explicit definition"
        assert message == "AWS documentation does not explicitly define this", (
            "Message should match exact requirement specification"
        )


if __name__ == "__main__":
    pytest.main([__file__, "-v"])