"""
Property-based tests for DocumentationMapper
Tests universal properties for AWS documentation sourcing and validation.
"""

import pytest
from hypothesis import given, strategies as st, assume, settings
from documentation_mapper import DocumentationMapper, ServiceDocumentation, PricingDetails
from models import DecisionDomain
import re


class TestDocumentationMapper:
    """Test suite for DocumentationMapper functionality."""

    def setup_method(self):
        """Set up test fixtures."""
        self.mapper = DocumentationMapper()

    @given(st.sampled_from([
        "EC2", "Lambda", "ECS", "EKS", "S3", "EBS", "EFS", "RDS", "DynamoDB"
    ]))
    @settings(max_examples=15)
    def test_property_1_documentation_source_validation(self, service_name):
        """
        Property 1: Documentation Source Validation
        For any service information provided by the system, all factual content should be 
        sourced exclusively from official AWS documentation and include valid documentation references.
        
        Feature: aws-decision-referee, Property 1: Documentation Source Validation
        Validates: Requirements 1.1, 1.3, 4.3, 4.4, 4.5, 5.4, 8.4
        """
        # Get service documentation
        docs = self.mapper.get_service_docs(service_name)
        
        # Verify documentation exists for known services
        assert docs is not None, f"Documentation should exist for service {service_name}"
        
        # Verify all URLs are from official AWS domains
        official_domains = [
            "docs.aws.amazon.com",
            "aws.amazon.com", 
            "d1.awsstatic.com"  # AWS whitepapers domain
        ]
        
        # Check main documentation URL
        assert any(domain in docs.main_docs_url for domain in official_domains), \
            f"Main docs URL must be from official AWS domain: {docs.main_docs_url}"
        
        # Check pricing URL
        assert any(domain in docs.pricing_url for domain in official_domains), \
            f"Pricing URL must be from official AWS domain: {docs.pricing_url}"
        
        # Check optional URLs if they exist
        if docs.best_practices_url:
            assert any(domain in docs.best_practices_url for domain in official_domains), \
                f"Best practices URL must be from official AWS domain: {docs.best_practices_url}"
        
        if docs.faq_url:
            assert any(domain in docs.faq_url for domain in official_domains), \
                f"FAQ URL must be from official AWS domain: {docs.faq_url}"
        
        # Check whitepaper URLs
        for whitepaper_url in docs.whitepaper_urls:
            assert any(domain in whitepaper_url for domain in official_domains), \
                f"Whitepaper URL must be from official AWS domain: {whitepaper_url}"
        
        # Verify URLs are well-formed HTTPS URLs
        url_pattern = re.compile(r'^https://[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}/')
        
        assert url_pattern.match(docs.main_docs_url), \
            f"Main docs URL must be valid HTTPS URL: {docs.main_docs_url}"
        assert url_pattern.match(docs.pricing_url), \
            f"Pricing URL must be valid HTTPS URL: {docs.pricing_url}"
        
        if docs.best_practices_url:
            assert url_pattern.match(docs.best_practices_url), \
                f"Best practices URL must be valid HTTPS URL: {docs.best_practices_url}"
        
        if docs.faq_url:
            assert url_pattern.match(docs.faq_url), \
                f"FAQ URL must be valid HTTPS URL: {docs.faq_url}"
        
        for whitepaper_url in docs.whitepaper_urls:
            assert url_pattern.match(whitepaper_url), \
                f"Whitepaper URL must be valid HTTPS URL: {whitepaper_url}"

        # Verify pricing information exists and has valid sources
        pricing = self.mapper.get_pricing_info(service_name)
        if pricing:
            assert any(domain in pricing.pricing_url for domain in official_domains), \
                f"Pricing info URL must be from official AWS domain: {pricing.pricing_url}"
            assert url_pattern.match(pricing.pricing_url), \
                f"Pricing info URL must be valid HTTPS URL: {pricing.pricing_url}"

        # Verify limitations have valid documentation references
        limitations = self.mapper.get_limitations(service_name)
        for limitation in limitations:
            assert any(domain in limitation.documentation_url for domain in official_domains), \
                f"Limitation documentation URL must be from official AWS domain: {limitation.documentation_url}"
            assert url_pattern.match(limitation.documentation_url), \
                f"Limitation documentation URL must be valid HTTPS URL: {limitation.documentation_url}"

    @given(st.sampled_from(list(DecisionDomain)))
    @settings(max_examples=10)
    def test_domain_services_have_documentation(self, domain):
        """
        Verify that all services in a domain have proper documentation.
        Extension of Property 1 for domain-specific validation.
        """
        services = self.mapper.get_services_by_domain(domain)
        
        # Each service in the domain should have documentation
        for service_name in services:
            docs = self.mapper.get_service_docs(service_name)
            assert docs is not None, f"Service {service_name} in domain {domain} should have documentation"
            
            # Verify the service name matches
            assert docs.service_name == service_name, \
                f"Documentation service name should match: expected {service_name}, got {docs.service_name}"

    def test_all_documentation_sources_are_official(self):
        """
        Verify that all documentation sources in the system are from official AWS domains.
        Comprehensive validation of Property 1 across all services.
        """
        all_urls = self.mapper.get_all_documentation_sources()
        
        official_domains = [
            "docs.aws.amazon.com",
            "aws.amazon.com", 
            "d1.awsstatic.com"  # AWS whitepapers domain
        ]
        
        url_pattern = re.compile(r'^https://[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}/')
        
        for url in all_urls:
            # Check that URL is from official domain
            assert any(domain in url for domain in official_domains), \
                f"URL must be from official AWS domain: {url}"
            
            # Check that URL is well-formed HTTPS
            assert url_pattern.match(url), \
                f"URL must be valid HTTPS URL: {url}"

    @given(st.text(min_size=1, max_size=50))
    @settings(max_examples=15)
    def test_missing_service_handling(self, unknown_service):
        """
        Test handling of services not in the documentation mapper.
        Validates graceful handling of unknown services.
        """
        # Assume the service is not in our known services
        assume(unknown_service not in self.mapper.get_current_services())
        assume(unknown_service not in self.mapper.get_deprecated_services())
        
        # Should return None for unknown services
        docs = self.mapper.get_service_docs(unknown_service)
        assert docs is None, f"Unknown service should return None: {unknown_service}"
        
        pricing = self.mapper.get_pricing_info(unknown_service)
        assert pricing is None, f"Unknown service pricing should return None: {unknown_service}"
        
        limitations = self.mapper.get_limitations(unknown_service)
        assert limitations == [], f"Unknown service limitations should return empty list: {unknown_service}"

    def test_documentation_completeness_for_known_services(self):
        """
        Verify that all known services have complete documentation sets.
        Validates Requirements 1.1, 4.3, 4.4, 4.5.
        """
        current_services = self.mapper.get_current_services()
        
        for service_name in current_services:
            # Each service should have documentation
            docs = self.mapper.get_service_docs(service_name)
            assert docs is not None, f"Service {service_name} should have documentation"
            
            # Required fields should be present
            assert docs.service_name == service_name
            assert docs.main_docs_url is not None and len(docs.main_docs_url) > 0
            assert docs.pricing_url is not None and len(docs.pricing_url) > 0
            
            # Pricing information should exist
            pricing = self.mapper.get_pricing_info(service_name)
            assert pricing is not None, f"Service {service_name} should have pricing information"
            assert pricing.service_name == service_name
            assert pricing.pricing_model is not None and len(pricing.pricing_model) > 0
            assert len(pricing.cost_factors) > 0, f"Service {service_name} should have cost factors"

    def test_url_format_consistency(self):
        """
        Test that all URLs follow consistent formatting patterns.
        Validates URL structure requirements from Property 1.
        """
        all_urls = self.mapper.get_all_documentation_sources()
        
        for url in all_urls:
            # All URLs should be HTTPS
            assert url.startswith("https://"), f"URL should use HTTPS: {url}"
            
            # URLs should not have trailing slashes inconsistently
            # (Allow both with and without, but be consistent per domain)
            assert not url.endswith("//"), f"URL should not have double trailing slashes: {url}"
            
            # URLs should not contain spaces or invalid characters
            assert " " not in url, f"URL should not contain spaces: {url}"
            assert "\n" not in url, f"URL should not contain newlines: {url}"
            assert "\t" not in url, f"URL should not contain tabs: {url}"

    @given(st.lists(
        st.sampled_from([
            "EC2", "Lambda", "S3", "RDS", "DynamoDB",  # Current services
            "SimpleDB", "CloudSearch",  # Deprecated services
            "FakeService", "NonExistentAWS"  # Unknown services
        ]),
        min_size=1,
        max_size=10
    ))
    @settings(max_examples=15)
    def test_property_12_current_service_currency(self, service_list):
        """
        Property 12: Current Service Currency
        For any AWS service included in recommendations, the service should be 
        currently active and not deprecated according to official AWS service status.
        
        Feature: aws-decision-referee, Property 12: Current Service Currency
        Validates: Requirements 9.2
        """
        # Filter services to get only current ones
        current_services = self.mapper.filter_current_services(service_list)
        
        # All returned services should be current
        for service_name in current_services:
            assert self.mapper.is_service_current(service_name), \
                f"Filtered service {service_name} should be current"
            assert not self.mapper.is_service_deprecated(service_name), \
                f"Filtered service {service_name} should not be deprecated"
        
        # Validate service names and check status
        validation_results = self.mapper.validate_service_names(service_list)
        
        for service_name, status in validation_results.items():
            if status == 'current':
                assert self.mapper.is_service_current(service_name)
                assert not self.mapper.is_service_deprecated(service_name)
            elif status == 'deprecated':
                assert self.mapper.is_service_deprecated(service_name)
                assert not self.mapper.is_service_current(service_name)
                # Deprecated services should not be in filtered results
                assert service_name not in current_services
            elif status == 'unknown':
                assert not self.mapper.is_service_current(service_name)
                assert not self.mapper.is_service_deprecated(service_name)
                # Unknown services should not be in filtered results
                assert service_name not in current_services

    @given(st.sampled_from(list(DecisionDomain)))
    @settings(max_examples=10)
    def test_domain_service_currency_validation(self, domain):
        """
        Test that domain-specific service filtering excludes deprecated services.
        Extension of Property 12 for domain-specific validation.
        """
        # Get current services for domain
        current_services = self.mapper.get_current_services_by_domain(domain)
        
        # All services in the filtered set should be current
        for service_name in current_services:
            assert self.mapper.is_service_current(service_name), \
                f"Domain service {service_name} should be current"
            assert not self.mapper.is_service_deprecated(service_name), \
                f"Domain service {service_name} should not be deprecated"
        
        # Validate currency for the entire domain
        domain_currency_valid = self.mapper.validate_service_currency_for_domain(domain)
        
        # If domain validation passes, no deprecated services should be in the domain
        if domain_currency_valid:
            all_domain_services = self.mapper.get_services_by_domain(domain)
            for service_name in all_domain_services:
                assert not self.mapper.is_service_deprecated(service_name), \
                    f"Domain {domain} should not contain deprecated service {service_name}"

    def test_service_status_report_accuracy(self):
        """
        Test that service status reporting provides accurate counts.
        Validates the accuracy of currency validation reporting.
        """
        report = self.mapper.get_service_status_report()
        
        # Verify overall counts
        assert 'overall' in report
        assert 'current' in report['overall']
        assert 'deprecated' in report['overall']
        assert 'total' in report['overall']
        
        # Verify counts match actual service sets
        current_services = self.mapper.get_current_services()
        deprecated_services = self.mapper.get_deprecated_services()
        
        assert report['overall']['current'] == len(current_services)
        assert report['overall']['deprecated'] == len(deprecated_services)
        assert report['overall']['total'] == len(current_services) + len(deprecated_services)
        
        # Verify domain-specific counts
        assert 'by_domain' in report
        
        for domain in DecisionDomain:
            domain_key = domain.value
            assert domain_key in report['by_domain']
            
            domain_services = self.mapper.get_services_by_domain(domain)
            domain_current = sum(1 for s in domain_services if self.mapper.is_service_current(s))
            domain_deprecated = sum(1 for s in domain_services if self.mapper.is_service_deprecated(s))
            
            assert report['by_domain'][domain_key]['current'] == domain_current
            assert report['by_domain'][domain_key]['deprecated'] == domain_deprecated
            assert report['by_domain'][domain_key]['total'] == len(domain_services)

    def test_deprecated_service_exclusion(self):
        """
        Test that deprecated services are properly excluded from recommendations.
        Validates Requirements 9.2 for deprecated service handling.
        """
        deprecated_services = self.mapper.get_deprecated_services()
        
        # Deprecated services should not appear in current service lists
        current_services = self.mapper.get_current_services()
        
        for deprecated_service in deprecated_services:
            assert deprecated_service not in current_services, \
                f"Deprecated service {deprecated_service} should not be in current services"
        
        # Deprecated services should be filtered out
        mixed_list = list(current_services)[:3] + list(deprecated_services)[:2]
        filtered_list = self.mapper.filter_current_services(mixed_list)
        
        for deprecated_service in deprecated_services:
            assert deprecated_service not in filtered_list, \
                f"Deprecated service {deprecated_service} should be filtered out"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
  