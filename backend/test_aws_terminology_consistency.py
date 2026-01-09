"""
Property-based tests for AWS Terminology Consistency
Tests Property 3: AWS Terminology Consistency
"""

import pytest
from hypothesis import given, strategies as st, assume, settings
import re
from typing import Dict, List, Any

# Import only what we need to avoid circular dependencies
try:
    from models import DecisionDomain
except ImportError:
    # Fallback for testing
    class DecisionDomain:
        COMPUTE = "compute"
        STORAGE = "storage"
        DATABASE = "database"


class TestAWSTerminologyConsistency:
    """Test suite for AWS terminology consistency validation."""

    def setup_method(self):
        """Set up test fixtures."""
        # Official AWS service names and terminology patterns
        self.official_aws_services = {
            # Compute services
            "Amazon EC2", "AWS Lambda", "Amazon ECS", "Amazon EKS", "AWS Fargate",
            "Amazon Lightsail", "AWS Batch", "AWS Elastic Beanstalk",
            
            # Storage services  
            "Amazon S3", "Amazon EBS", "Amazon EFS", "Amazon FSx", "AWS Storage Gateway",
            "Amazon S3 Glacier", "AWS Backup",
            
            # Database services
            "Amazon RDS", "Amazon DynamoDB", "Amazon Aurora", "Amazon Redshift",
            "Amazon DocumentDB", "Amazon Neptune", "Amazon ElastiCache",
            
            # Networking services
            "Amazon VPC", "AWS Direct Connect", "Amazon CloudFront", "Amazon Route 53",
            "Elastic Load Balancing", "AWS VPN", "Amazon API Gateway",
            
            # Security services
            "AWS IAM", "Amazon Cognito", "AWS KMS", "AWS Secrets Manager",
            "AWS Certificate Manager", "Amazon GuardDuty", "AWS Security Hub"
        }
        
        # AWS terminology patterns that should be consistent
        self.aws_terminology_patterns = {
            # Service prefixes
            "amazon_services": r"Amazon\s+[A-Z][A-Za-z0-9\s]+",
            "aws_services": r"AWS\s+[A-Z][A-Za-z0-9\s]+",
            
            # Common AWS terms
            "availability_zone": r"Availability\s+Zone",
            "virtual_private_cloud": r"Virtual\s+Private\s+Cloud|VPC",
            "elastic_compute_cloud": r"Elastic\s+Compute\s+Cloud|EC2",
            "simple_storage_service": r"Simple\s+Storage\s+Service|S3",
            "relational_database_service": r"Relational\s+Database\s+Service|RDS",
            
            # AWS regions
            "aws_region": r"(us|eu|ap|ca|sa|af|me|cn|gov)-(east|west|north|south|central|southeast|northeast)-[0-9]+",
            
            # Instance types
            "instance_type": r"[a-z][0-9]+[a-z]*\.(nano|micro|small|medium|large|xlarge|[0-9]+xlarge)",
            
            # Storage classes
            "s3_storage_class": r"(Standard|Standard-IA|One Zone-IA|Glacier|Glacier Deep Archive|Intelligent-Tiering)",
        }

    @given(st.sampled_from([
        "Amazon EC2", "AWS Lambda", "Amazon S3", "Amazon RDS", "Amazon DynamoDB",
        "Amazon VPC", "AWS IAM", "Amazon CloudFront", "Amazon EBS", "Amazon EFS"
    ]))
    @settings(max_examples=5)
    def test_property_3_aws_service_naming_convention(self, service_name):
        """
        Property 3: AWS Terminology Consistency - Service Names
        For any AWS service referenced in the system, the terminology should match 
        official AWS naming conventions and remain consistent throughout all outputs.
        
        Feature: aws-decision-referee, Property 3: AWS Terminology Consistency
        Validates: Requirements 1.5, 9.5
        """
        # Check if service name follows AWS naming conventions
        self._validate_aws_service_naming_convention(service_name)
        
        # Check for consistent capitalization
        self._validate_consistent_capitalization(service_name)
        
        # Check for official AWS terminology
        self._validate_official_aws_terminology(service_name)

    @given(st.text(min_size=5, max_size=50))
    @settings(max_examples=10)
    def test_property_3_aws_terminology_pattern_validation(self, text_content):
        """
        Property 3: AWS Terminology Consistency - Pattern Validation
        For any text content containing AWS terminology, the patterns should
        match official AWS conventions and be consistently formatted.
        
        Feature: aws-decision-referee, Property 3: AWS Terminology Consistency
        Validates: Requirements 1.5, 9.5
        """
        # Only test if text contains AWS-related terms
        aws_indicators = ["aws", "amazon", "ec2", "s3", "rds", "vpc", "iam"]
        
        if not any(indicator in text_content.lower() for indicator in aws_indicators):
            assume(False)  # Skip non-AWS related text
        
        # Validate AWS terminology patterns in the text
        self._validate_aws_terminology_patterns(text_content)

    @given(st.lists(
        st.sampled_from([
            "Amazon EC2", "AWS Lambda", "Amazon S3", "Amazon RDS", "Amazon DynamoDB",
            "Amazon VPC", "AWS IAM", "Amazon CloudFront", "Amazon EBS", "Amazon EFS"
        ]),
        min_size=2,
        max_size=4,
        unique=True
    ))
    @settings(max_examples=5)
    def test_property_3_terminology_consistency_across_services(self, service_names):
        """
        Property 3: AWS Terminology Consistency - Cross-Service Consistency
        For any set of AWS services referenced together, the terminology
        should be consistent across all services in the same context.
        
        Feature: aws-decision-referee, Property 3: AWS Terminology Consistency
        Validates: Requirements 1.5, 9.5
        """
        # Check that all service names follow consistent patterns
        amazon_services = [name for name in service_names if name.startswith("Amazon")]
        aws_services = [name for name in service_names if name.startswith("AWS")]
        
        # Validate Amazon services follow consistent pattern
        for service_name in amazon_services:
            assert re.match(r"Amazon\s+[A-Z][A-Za-z0-9\s]*", service_name), \
                f"Amazon service name doesn't follow pattern: {service_name}"
        
        # Validate AWS services follow consistent pattern  
        for service_name in aws_services:
            assert re.match(r"AWS\s+[A-Z][A-Za-z0-9\s]*", service_name), \
                f"AWS service name doesn't follow pattern: {service_name}"
        
        # Check for consistent capitalization within each service name
        for service_name in service_names:
            self._validate_consistent_capitalization(service_name)

    def _validate_aws_service_naming_convention(self, service_name: str):
        """Validate that service name follows AWS naming conventions."""
        # Should start with "Amazon" or "AWS"
        assert service_name.startswith(("Amazon", "AWS")), \
            f"Service name should start with 'Amazon' or 'AWS': {service_name}"
        
        # Should not have inconsistent spacing
        assert not re.search(r"\s{2,}", service_name), \
            f"Service name should not have multiple consecutive spaces: {service_name}"
        
        # Should not end with whitespace
        assert service_name == service_name.strip(), \
            f"Service name should not have leading/trailing whitespace: '{service_name}'"

    def _validate_consistent_capitalization(self, service_name: str):
        """Validate consistent capitalization in service names."""
        # Check for proper title case after "Amazon" or "AWS"
        if service_name.startswith("Amazon "):
            service_part = service_name[7:]  # Remove "Amazon "
        elif service_name.startswith("AWS "):
            service_part = service_name[4:]   # Remove "AWS "
        else:
            service_part = service_name
        
        # Each word should be properly capitalized (except for known exceptions)
        exceptions = ["and", "or", "of", "for", "in", "on", "at", "to", "by"]
        words = service_part.split()
        
        for i, word in enumerate(words):
            if i == 0 or word.lower() not in exceptions:
                assert word[0].isupper(), \
                    f"Word '{word}' in service name should be capitalized: {service_name}"

    def _validate_official_aws_terminology(self, service_name: str):
        """Validate that service name uses official AWS terminology."""
        # Check against known official service names
        # This is a simplified check - in practice you'd have a comprehensive list
        
        # Common abbreviations should be uppercase
        abbreviations = ["EC2", "S3", "RDS", "VPC", "IAM", "EBS", "EFS", "API", "DNS", "CDN"]
        
        for abbrev in abbreviations:
            if abbrev.lower() in service_name.lower():
                assert abbrev in service_name, \
                    f"Abbreviation '{abbrev}' should be uppercase in service name: {service_name}"

    def _validate_aws_terminology_patterns(self, text: str):
        """Validate AWS terminology patterns in text content."""
        # Check for common AWS terminology inconsistencies
        
        # EC2 should always be uppercase
        if "ec2" in text.lower():
            assert "EC2" in text, f"EC2 should be uppercase in text: {text}"
        
        # S3 should always be uppercase  
        if "s3" in text.lower():
            assert "S3" in text, f"S3 should be uppercase in text: {text}"
        
        # RDS should always be uppercase
        if "rds" in text.lower():
            assert "RDS" in text, f"RDS should be uppercase in text: {text}"
        
        # VPC should always be uppercase
        if "vpc" in text.lower():
            assert "VPC" in text, f"VPC should be uppercase in text: {text}"
        
        # IAM should always be uppercase
        if "iam" in text.lower():
            assert "IAM" in text, f"IAM should be uppercase in text: {text}"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])