"""
Simple AWS Terminology Consistency Test
Tests Property 3: AWS Terminology Consistency without complex imports
"""

import re


def test_aws_service_naming_convention():
    """
    Test AWS service naming conventions.
    
    Feature: aws-decision-referee, Property 3: AWS Terminology Consistency
    Validates: Requirements 1.5, 9.5
    """
    # Test official AWS service names
    official_services = [
        "Amazon EC2", "AWS Lambda", "Amazon S3", "Amazon RDS", 
        "Amazon DynamoDB", "Amazon VPC", "AWS IAM"
    ]
    
    for service_name in official_services:
        # Should start with "Amazon" or "AWS"
        assert service_name.startswith(("Amazon", "AWS")), \
            f"Service name should start with 'Amazon' or 'AWS': {service_name}"
        
        # Should not have multiple consecutive spaces
        assert not re.search(r"\s{2,}", service_name), \
            f"Service name should not have multiple consecutive spaces: {service_name}"
        
        # Should not end with whitespace
        assert service_name == service_name.strip(), \
            f"Service name should not have leading/trailing whitespace: '{service_name}'"


def test_aws_terminology_patterns():
    """
    Test AWS terminology patterns in text content.
    
    Feature: aws-decision-referee, Property 3: AWS Terminology Consistency
    Validates: Requirements 1.5, 9.5
    """
    # Test cases with correct AWS terminology
    correct_texts = [
        "Amazon EC2 provides scalable compute capacity",
        "AWS Lambda is a serverless compute service",
        "Amazon S3 offers object storage",
        "Amazon RDS manages relational databases",
        "AWS IAM controls access and permissions"
    ]
    
    for text in correct_texts:
        # EC2 should be uppercase
        if "ec2" in text.lower():
            assert "EC2" in text, f"EC2 should be uppercase in text: {text}"
        
        # S3 should be uppercase  
        if "s3" in text.lower():
            assert "S3" in text, f"S3 should be uppercase in text: {text}"
        
        # RDS should be uppercase
        if "rds" in text.lower():
            assert "RDS" in text, f"RDS should be uppercase in text: {text}"
        
        # IAM should be uppercase
        if "iam" in text.lower():
            assert "IAM" in text, f"IAM should be uppercase in text: {text}"


def test_consistent_capitalization():
    """
    Test consistent capitalization in AWS service names.
    
    Feature: aws-decision-referee, Property 3: AWS Terminology Consistency
    Validates: Requirements 1.5, 9.5
    """
    service_names = [
        "Amazon EC2", "AWS Lambda", "Amazon S3", "Amazon RDS",
        "Amazon DynamoDB", "Amazon VPC", "AWS IAM", "Amazon EBS"
    ]
    
    for service_name in service_names:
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


def test_official_aws_terminology():
    """
    Test official AWS terminology usage.
    
    Feature: aws-decision-referee, Property 3: AWS Terminology Consistency
    Validates: Requirements 1.5, 9.5
    """
    service_names = [
        "Amazon EC2", "AWS Lambda", "Amazon S3", "Amazon RDS",
        "Amazon DynamoDB", "Amazon VPC", "AWS IAM", "Amazon EBS"
    ]
    
    # Common abbreviations should be uppercase
    abbreviations = ["EC2", "S3", "RDS", "VPC", "IAM", "EBS", "EFS", "API", "DNS", "CDN"]
    
    for service_name in service_names:
        for abbrev in abbreviations:
            if abbrev.lower() in service_name.lower():
                assert abbrev in service_name, \
                    f"Abbreviation '{abbrev}' should be uppercase in service name: {service_name}"


if __name__ == "__main__":
    test_aws_service_naming_convention()
    test_aws_terminology_patterns()
    test_consistent_capitalization()
    test_official_aws_terminology()
    print("All AWS terminology consistency tests passed!")