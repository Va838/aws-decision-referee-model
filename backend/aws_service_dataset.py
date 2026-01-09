"""
Comprehensive AWS Service Dataset for Testing
Contains metadata for current AWS services across all domains.
"""

from typing import Dict, List, Any
from models import DecisionDomain


class AWSServiceDataset:
    """
    Comprehensive dataset of AWS services for testing and validation.
    Contains current service information across all decision domains.
    """
    
    def __init__(self):
        """Initialize the AWS service dataset."""
        self._service_data = self._initialize_service_data()
        self._domain_mappings = self._initialize_domain_mappings()
    
    def _initialize_service_data(self) -> Dict[str, Dict[str, Any]]:
        """Initialize comprehensive AWS service data."""
        return {
            # Compute Services
            "EC2": {
                "category": "Compute",
                "description": "Virtual servers in the cloud",
                "current_status": "active",
                "complexity_rating": 3,
                "free_tier_eligible": True,
                "pricing_model": "pay-as-you-go",
                "documentation_url": "https://docs.aws.amazon.com/ec2/",
                "use_cases": ["web applications", "batch processing", "high-performance computing"]
            },
            "Lambda": {
                "category": "Compute",
                "description": "Serverless compute service",
                "current_status": "active",
                "complexity_rating": 2,
                "free_tier_eligible": True,
                "pricing_model": "pay-per-request",
                "documentation_url": "https://docs.aws.amazon.com/lambda/",
                "use_cases": ["event-driven applications", "microservices", "data processing"]
            },
            "ECS": {
                "category": "Compute",
                "description": "Container orchestration service",
                "current_status": "active",
                "complexity_rating": 3,
                "free_tier_eligible": False,
                "pricing_model": "pay-for-resources",
                "documentation_url": "https://docs.aws.amazon.com/ecs/",
                "use_cases": ["containerized applications", "microservices", "batch processing"]
            },
            "EKS": {
                "category": "Compute",
                "description": "Managed Kubernetes service",
                "current_status": "active",
                "complexity_rating": 4,
                "free_tier_eligible": False,
                "pricing_model": "cluster-plus-resources",
                "documentation_url": "https://docs.aws.amazon.com/eks/",
                "use_cases": ["kubernetes workloads", "container orchestration", "cloud-native applications"]
            },
            "Fargate": {
                "category": "Compute",
                "description": "Serverless containers",
                "current_status": "active",
                "complexity_rating": 2,
                "free_tier_eligible": False,
                "pricing_model": "pay-per-task",
                "documentation_url": "https://docs.aws.amazon.com/fargate/",
                "use_cases": ["serverless containers", "microservices", "batch jobs"]
            },
            "Batch": {
                "category": "Compute",
                "description": "Batch computing service",
                "current_status": "active",
                "complexity_rating": 3,
                "free_tier_eligible": False,
                "pricing_model": "pay-for-resources",
                "documentation_url": "https://docs.aws.amazon.com/batch/",
                "use_cases": ["batch processing", "scientific computing", "data analysis"]
            },
            
            # Storage Services
            "S3": {
                "category": "Storage",
                "description": "Object storage service",
                "current_status": "active",
                "complexity_rating": 2,
                "free_tier_eligible": True,
                "pricing_model": "pay-per-use",
                "documentation_url": "https://docs.aws.amazon.com/s3/",
                "use_cases": ["backup and restore", "data archiving", "static websites"]
            },
            "EBS": {
                "category": "Storage",
                "description": "Block storage for EC2",
                "current_status": "active",
                "complexity_rating": 2,
                "free_tier_eligible": True,
                "pricing_model": "pay-per-gb",
                "documentation_url": "https://docs.aws.amazon.com/ebs/",
                "use_cases": ["database storage", "file systems", "boot volumes"]
            },
            "EFS": {
                "category": "Storage",
                "description": "Managed file system",
                "current_status": "active",
                "complexity_rating": 2,
                "free_tier_eligible": True,
                "pricing_model": "pay-per-use",
                "documentation_url": "https://docs.aws.amazon.com/efs/",
                "use_cases": ["shared storage", "content repositories", "data analytics"]
            },
            "FSx": {
                "category": "Storage",
                "description": "High-performance file systems",
                "current_status": "active",
                "complexity_rating": 3,
                "free_tier_eligible": False,
                "pricing_model": "pay-per-gb",
                "documentation_url": "https://docs.aws.amazon.com/fsx/",
                "use_cases": ["high-performance computing", "machine learning", "media processing"]
            },
            "Storage Gateway": {
                "category": "Storage",
                "description": "Hybrid cloud storage",
                "current_status": "active",
                "complexity_rating": 3,
                "free_tier_eligible": False,
                "pricing_model": "pay-per-use",
                "documentation_url": "https://docs.aws.amazon.com/storagegateway/",
                "use_cases": ["hybrid storage", "backup to cloud", "data migration"]
            },
            
            # Database Services
            "RDS": {
                "category": "Database",
                "description": "Managed relational database",
                "current_status": "active",
                "complexity_rating": 2,
                "free_tier_eligible": True,
                "pricing_model": "pay-per-hour",
                "documentation_url": "https://docs.aws.amazon.com/rds/",
                "use_cases": ["web applications", "e-commerce", "enterprise applications"]
            },
            "DynamoDB": {
                "category": "Database",
                "description": "NoSQL database service",
                "current_status": "active",
                "complexity_rating": 3,
                "free_tier_eligible": True,
                "pricing_model": "pay-per-request",
                "documentation_url": "https://docs.aws.amazon.com/dynamodb/",
                "use_cases": ["mobile applications", "gaming", "IoT applications"]
            },
            "Aurora": {
                "category": "Database",
                "description": "Cloud-native relational database",
                "current_status": "active",
                "complexity_rating": 3,
                "free_tier_eligible": False,
                "pricing_model": "pay-per-use",
                "documentation_url": "https://docs.aws.amazon.com/aurora/",
                "use_cases": ["high-performance applications", "enterprise workloads", "SaaS applications"]
            },
            "DocumentDB": {
                "category": "Database",
                "description": "MongoDB-compatible database",
                "current_status": "active",
                "complexity_rating": 3,
                "free_tier_eligible": False,
                "pricing_model": "pay-per-hour",
                "documentation_url": "https://docs.aws.amazon.com/documentdb/",
                "use_cases": ["content management", "catalogs", "user profiles"]
            },
            "ElastiCache": {
                "category": "Database",
                "description": "In-memory caching service",
                "current_status": "active",
                "complexity_rating": 3,
                "free_tier_eligible": True,
                "pricing_model": "pay-per-hour",
                "documentation_url": "https://docs.aws.amazon.com/elasticache/",
                "use_cases": ["session storage", "real-time analytics", "caching"]
            },
            "Redshift": {
                "category": "Database",
                "description": "Data warehouse service",
                "current_status": "active",
                "complexity_rating": 4,
                "free_tier_eligible": False,
                "pricing_model": "pay-per-hour",
                "documentation_url": "https://docs.aws.amazon.com/redshift/",
                "use_cases": ["data warehousing", "business intelligence", "analytics"]
            },
            
            # Networking Services
            "VPC": {
                "category": "Networking",
                "description": "Virtual private cloud",
                "current_status": "active",
                "complexity_rating": 3,
                "free_tier_eligible": True,
                "pricing_model": "free-with-usage-charges",
                "documentation_url": "https://docs.aws.amazon.com/vpc/",
                "use_cases": ["network isolation", "hybrid connectivity", "multi-tier applications"]
            },
            "CloudFront": {
                "category": "Networking",
                "description": "Content delivery network",
                "current_status": "active",
                "complexity_rating": 2,
                "free_tier_eligible": True,
                "pricing_model": "pay-per-use",
                "documentation_url": "https://docs.aws.amazon.com/cloudfront/",
                "use_cases": ["website acceleration", "video streaming", "API acceleration"]
            },
            "Route53": {
                "category": "Networking",
                "description": "DNS web service",
                "current_status": "active",
                "complexity_rating": 2,
                "free_tier_eligible": False,
                "pricing_model": "pay-per-query",
                "documentation_url": "https://docs.aws.amazon.com/route53/",
                "use_cases": ["domain registration", "DNS routing", "health checking"]
            },
            "ELB": {
                "category": "Networking",
                "description": "Load balancing service",
                "current_status": "active",
                "complexity_rating": 2,
                "free_tier_eligible": True,
                "pricing_model": "pay-per-hour-plus-usage",
                "documentation_url": "https://docs.aws.amazon.com/elasticloadbalancing/",
                "use_cases": ["application load balancing", "high availability", "auto scaling"]
            },
            "API Gateway": {
                "category": "Networking",
                "description": "API management service",
                "current_status": "active",
                "complexity_rating": 2,
                "free_tier_eligible": True,
                "pricing_model": "pay-per-request",
                "documentation_url": "https://docs.aws.amazon.com/apigateway/",
                "use_cases": ["REST APIs", "WebSocket APIs", "microservices"]
            },
            
            # Security & IAM Services
            "IAM": {
                "category": "Security",
                "description": "Identity and access management",
                "current_status": "active",
                "complexity_rating": 3,
                "free_tier_eligible": True,
                "pricing_model": "free",
                "documentation_url": "https://docs.aws.amazon.com/iam/",
                "use_cases": ["access control", "user management", "role-based permissions"]
            },
            "Cognito": {
                "category": "Security",
                "description": "User authentication service",
                "current_status": "active",
                "complexity_rating": 2,
                "free_tier_eligible": True,
                "pricing_model": "pay-per-user",
                "documentation_url": "https://docs.aws.amazon.com/cognito/",
                "use_cases": ["user sign-up/sign-in", "social identity providers", "mobile authentication"]
            },
            "KMS": {
                "category": "Security",
                "description": "Key management service",
                "current_status": "active",
                "complexity_rating": 3,
                "free_tier_eligible": True,
                "pricing_model": "pay-per-key-plus-usage",
                "documentation_url": "https://docs.aws.amazon.com/kms/",
                "use_cases": ["encryption key management", "data protection", "compliance"]
            },
            "Secrets Manager": {
                "category": "Security",
                "description": "Secrets management service",
                "current_status": "active",
                "complexity_rating": 2,
                "free_tier_eligible": False,
                "pricing_model": "pay-per-secret",
                "documentation_url": "https://docs.aws.amazon.com/secretsmanager/",
                "use_cases": ["database credentials", "API keys", "password rotation"]
            },
            "WAF": {
                "category": "Security",
                "description": "Web application firewall",
                "current_status": "active",
                "complexity_rating": 3,
                "free_tier_eligible": False,
                "pricing_model": "pay-per-rule-plus-requests",
                "documentation_url": "https://docs.aws.amazon.com/waf/",
                "use_cases": ["web application protection", "DDoS mitigation", "bot protection"]
            },
            
            # Application Integration Services
            "SQS": {
                "category": "Application Integration",
                "description": "Message queuing service",
                "current_status": "active",
                "complexity_rating": 2,
                "free_tier_eligible": True,
                "pricing_model": "pay-per-request",
                "documentation_url": "https://docs.aws.amazon.com/sqs/",
                "use_cases": ["decoupling applications", "message buffering", "batch processing"]
            },
            "SNS": {
                "category": "Application Integration",
                "description": "Notification service",
                "current_status": "active",
                "complexity_rating": 2,
                "free_tier_eligible": True,
                "pricing_model": "pay-per-message",
                "documentation_url": "https://docs.aws.amazon.com/sns/",
                "use_cases": ["push notifications", "email/SMS alerts", "fan-out messaging"]
            },
            "EventBridge": {
                "category": "Application Integration",
                "description": "Event bus service",
                "current_status": "active",
                "complexity_rating": 3,
                "free_tier_eligible": True,
                "pricing_model": "pay-per-event",
                "documentation_url": "https://docs.aws.amazon.com/eventbridge/",
                "use_cases": ["event-driven architectures", "application integration", "SaaS integration"]
            },
            "Step Functions": {
                "category": "Application Integration",
                "description": "Workflow orchestration",
                "current_status": "active",
                "complexity_rating": 3,
                "free_tier_eligible": True,
                "pricing_model": "pay-per-transition",
                "documentation_url": "https://docs.aws.amazon.com/step-functions/",
                "use_cases": ["workflow coordination", "microservices orchestration", "data processing pipelines"]
            }
        }
    
    def _initialize_domain_mappings(self) -> Dict[str, List[str]]:
        """Initialize domain to service mappings."""
        return {
            "compute": ["EC2", "Lambda", "ECS", "EKS", "Fargate", "Batch"],
            "storage": ["S3", "EBS", "EFS", "FSx", "Storage Gateway"],
            "database": ["RDS", "DynamoDB", "Aurora", "DocumentDB", "ElastiCache", "Redshift"],
            "networking": ["VPC", "CloudFront", "Route53", "ELB", "API Gateway"],
            "security_iam": ["IAM", "Cognito", "KMS", "Secrets Manager", "WAF"],
            "application_architecture": ["SQS", "SNS", "EventBridge", "Step Functions", "API Gateway"],
            "cost_optimization": ["S3", "Lambda", "EC2", "RDS", "CloudFront"],
            "scalability_strategy": ["Lambda", "DynamoDB", "ECS", "EKS", "Auto Scaling"],
            "reliability_dr": ["RDS", "S3", "EBS", "Route53", "ELB"],
            "migration_strategy": ["Storage Gateway", "Database Migration Service", "Server Migration Service"]
        }
    
    def get_service_data(self, service_name: str) -> Dict[str, Any]:
        """Get data for a specific service."""
        return self._service_data.get(service_name, {})
    
    def get_services_by_domain(self, domain: str) -> List[str]:
        """Get services for a specific domain."""
        return self._domain_mappings.get(domain, [])
    
    def get_all_services(self) -> List[str]:
        """Get all service names."""
        return list(self._service_data.keys())
    
    def get_current_services(self) -> List[str]:
        """Get all currently active services."""
        return [
            service_name for service_name, data in self._service_data.items()
            if data.get('current_status') == 'active'
        ]
    
    def get_free_tier_services(self) -> List[str]:
        """Get services eligible for free tier."""
        return [
            service_name for service_name, data in self._service_data.items()
            if data.get('free_tier_eligible', False)
        ]
    
    def get_services_by_complexity(self, max_complexity: int) -> List[str]:
        """Get services with complexity rating at or below the specified level."""
        return [
            service_name for service_name, data in self._service_data.items()
            if data.get('complexity_rating', 5) <= max_complexity
        ]
    
    def validate_service_currency(self) -> Dict[str, Any]:
        """Validate that all services are current and not deprecated."""
        validation_results = {
            'total_services': len(self._service_data),
            'active_services': 0,
            'deprecated_services': 0,
            'unknown_status_services': 0,
            'deprecated_service_list': [],
            'unknown_status_list': []
        }
        
        for service_name, data in self._service_data.items():
            status = data.get('current_status', 'unknown')
            
            if status == 'active':
                validation_results['active_services'] += 1
            elif status == 'deprecated':
                validation_results['deprecated_services'] += 1
                validation_results['deprecated_service_list'].append(service_name)
            else:
                validation_results['unknown_status_services'] += 1
                validation_results['unknown_status_list'].append(service_name)
        
        validation_results['currency_score'] = (
            validation_results['active_services'] / validation_results['total_services']
        ) * 100
        
        return validation_results
    
    def get_service_statistics(self) -> Dict[str, Any]:
        """Get comprehensive statistics about the service dataset."""
        stats = {
            'total_services': len(self._service_data),
            'services_by_domain': {},
            'services_by_complexity': {},
            'free_tier_services': len(self.get_free_tier_services()),
            'pricing_models': {},
            'complexity_distribution': {}
        }
        
        # Count services by domain
        for domain, services in self._domain_mappings.items():
            stats['services_by_domain'][domain] = len(services)
        
        # Count services by complexity
        for complexity in range(1, 6):
            services = self.get_services_by_complexity(complexity)
            stats['services_by_complexity'][f'complexity_{complexity}_or_below'] = len(services)
        
        # Count pricing models
        for service_name, data in self._service_data.items():
            pricing_model = data.get('pricing_model', 'unknown')
            stats['pricing_models'][pricing_model] = stats['pricing_models'].get(pricing_model, 0) + 1
        
        # Complexity distribution
        for service_name, data in self._service_data.items():
            complexity = data.get('complexity_rating', 0)
            stats['complexity_distribution'][f'level_{complexity}'] = stats['complexity_distribution'].get(f'level_{complexity}', 0) + 1
        
        return stats


# Global dataset instance
aws_service_dataset = AWSServiceDataset()