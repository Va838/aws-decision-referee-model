"""
AWS Documentation Mapper
Maps AWS services to official documentation sources and manages service metadata.
"""

from typing import Dict, List, Optional, Set
from dataclasses import dataclass
from models import AWSService, CostModel, DecisionDomain
import logging

logger = logging.getLogger(__name__)


@dataclass
class ServiceDocumentation:
    """Documentation references for an AWS service."""
    service_name: str
    main_docs_url: str
    pricing_url: str
    best_practices_url: Optional[str] = None
    faq_url: Optional[str] = None
    whitepaper_urls: List[str] = None

    def __post_init__(self):
        if self.whitepaper_urls is None:
            self.whitepaper_urls = []


@dataclass
class PricingDetails:
    """Pricing information for an AWS service."""
    service_name: str
    pricing_model: str
    cost_factors: List[str]
    hidden_costs: List[str]
    free_tier_eligible: bool
    pricing_url: str


@dataclass
class Limitation:
    """AWS service limitation with documentation reference."""
    description: str
    documentation_url: str
    category: str  # performance, scaling, regional, etc.


class DocumentationMapper:
    """
    Maps AWS services to official documentation sources and manages service metadata.
    All information is sourced exclusively from official AWS documentation.
    """

    def __init__(self):
        """Initialize the documentation mapper with AWS service metadata."""
        self._service_docs: Dict[str, ServiceDocumentation] = {}
        self._pricing_details: Dict[str, PricingDetails] = {}
        self._service_limitations: Dict[str, List[Limitation]] = {}
        self._domain_services: Dict[DecisionDomain, Set[str]] = {}
        self._current_services: Set[str] = set()
        self._deprecated_services: Set[str] = set()
        
        self._initialize_service_mappings()

    def _initialize_service_mappings(self):
        """Initialize internal mappings of AWS services to documentation."""
        
        # Compute Services
        self._add_service_documentation(
            "EC2",
            ServiceDocumentation(
                service_name="EC2",
                main_docs_url="https://docs.aws.amazon.com/ec2/",
                pricing_url="https://aws.amazon.com/ec2/pricing/",
                best_practices_url="https://docs.aws.amazon.com/ec2/latest/userguide/ec2-best-practices.html",
                faq_url="https://aws.amazon.com/ec2/faqs/",
                whitepaper_urls=[
                    "https://docs.aws.amazon.com/whitepapers/latest/cost-optimization-right-sizing/welcome.html"
                ]
            ),
            DecisionDomain.COMPUTE
        )

        self._add_service_documentation(
            "Lambda",
            ServiceDocumentation(
                service_name="Lambda",
                main_docs_url="https://docs.aws.amazon.com/lambda/",
                pricing_url="https://aws.amazon.com/lambda/pricing/",
                best_practices_url="https://docs.aws.amazon.com/lambda/latest/dg/best-practices.html",
                faq_url="https://aws.amazon.com/lambda/faqs/",
                whitepaper_urls=[
                    "https://docs.aws.amazon.com/whitepapers/latest/serverless-architectures-lambda/welcome.html"
                ]
            ),
            DecisionDomain.COMPUTE
        )

        self._add_service_documentation(
            "ECS",
            ServiceDocumentation(
                service_name="ECS",
                main_docs_url="https://docs.aws.amazon.com/ecs/",
                pricing_url="https://aws.amazon.com/ecs/pricing/",
                best_practices_url="https://docs.aws.amazon.com/AmazonECS/latest/bestpracticesguide/",
                faq_url="https://aws.amazon.com/ecs/faqs/"
            ),
            DecisionDomain.COMPUTE
        )

        self._add_service_documentation(
            "EKS",
            ServiceDocumentation(
                service_name="EKS",
                main_docs_url="https://docs.aws.amazon.com/eks/",
                pricing_url="https://aws.amazon.com/eks/pricing/",
                best_practices_url="https://docs.aws.amazon.com/eks/latest/userguide/best-practices.html",
                faq_url="https://aws.amazon.com/eks/faqs/"
            ),
            DecisionDomain.COMPUTE
        )

        # Storage Services
        self._add_service_documentation(
            "S3",
            ServiceDocumentation(
                service_name="S3",
                main_docs_url="https://docs.aws.amazon.com/s3/",
                pricing_url="https://aws.amazon.com/s3/pricing/",
                best_practices_url="https://docs.aws.amazon.com/s3/latest/userguide/optimizing-performance.html",
                faq_url="https://aws.amazon.com/s3/faqs/",
                whitepaper_urls=[
                    "https://docs.aws.amazon.com/whitepapers/latest/s3-optimizing-performance-best-practices/welcome.html"
                ]
            ),
            DecisionDomain.STORAGE
        )

        self._add_service_documentation(
            "EBS",
            ServiceDocumentation(
                service_name="EBS",
                main_docs_url="https://docs.aws.amazon.com/ebs/",
                pricing_url="https://aws.amazon.com/ebs/pricing/",
                best_practices_url="https://docs.aws.amazon.com/ebs/latest/userguide/ebs-optimizing.html",
                faq_url="https://aws.amazon.com/ebs/faqs/"
            ),
            DecisionDomain.STORAGE
        )

        self._add_service_documentation(
            "EFS",
            ServiceDocumentation(
                service_name="EFS",
                main_docs_url="https://docs.aws.amazon.com/efs/",
                pricing_url="https://aws.amazon.com/efs/pricing/",
                best_practices_url="https://docs.aws.amazon.com/efs/latest/ug/performance.html",
                faq_url="https://aws.amazon.com/efs/faqs/"
            ),
            DecisionDomain.STORAGE
        )

        # Database Services
        self._add_service_documentation(
            "RDS",
            ServiceDocumentation(
                service_name="RDS",
                main_docs_url="https://docs.aws.amazon.com/rds/",
                pricing_url="https://aws.amazon.com/rds/pricing/",
                best_practices_url="https://docs.aws.amazon.com/rds/latest/userguide/CHAP_BestPractices.html",
                faq_url="https://aws.amazon.com/rds/faqs/"
            ),
            DecisionDomain.DATABASE
        )

        self._add_service_documentation(
            "DynamoDB",
            ServiceDocumentation(
                service_name="DynamoDB",
                main_docs_url="https://docs.aws.amazon.com/dynamodb/",
                pricing_url="https://aws.amazon.com/dynamodb/pricing/",
                best_practices_url="https://docs.aws.amazon.com/dynamodb/latest/developerguide/best-practices.html",
                faq_url="https://aws.amazon.com/dynamodb/faqs/",
                whitepaper_urls=[
                    "https://docs.aws.amazon.com/whitepapers/latest/comparing-dynamodb-and-hbase-for-scale/welcome.html"
                ]
            ),
            DecisionDomain.DATABASE
        )

        # Networking Services
        self._add_service_documentation(
            "VPC",
            ServiceDocumentation(
                service_name="VPC",
                main_docs_url="https://docs.aws.amazon.com/vpc/",
                pricing_url="https://aws.amazon.com/vpc/pricing/",
                best_practices_url="https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-best-practices.html",
                faq_url="https://aws.amazon.com/vpc/faqs/"
            ),
            DecisionDomain.NETWORKING
        )

        self._add_service_documentation(
            "CloudFront",
            ServiceDocumentation(
                service_name="CloudFront",
                main_docs_url="https://docs.aws.amazon.com/cloudfront/",
                pricing_url="https://aws.amazon.com/cloudfront/pricing/",
                best_practices_url="https://docs.aws.amazon.com/cloudfront/latest/developerguide/best-practices.html",
                faq_url="https://aws.amazon.com/cloudfront/faqs/"
            ),
            DecisionDomain.NETWORKING
        )

        self._add_service_documentation(
            "Route53",
            ServiceDocumentation(
                service_name="Route53",
                main_docs_url="https://docs.aws.amazon.com/route53/",
                pricing_url="https://aws.amazon.com/route53/pricing/",
                best_practices_url="https://docs.aws.amazon.com/route53/latest/developerguide/best-practices-dns.html",
                faq_url="https://aws.amazon.com/route53/faqs/"
            ),
            DecisionDomain.NETWORKING
        )

        # Security & IAM Services
        self._add_service_documentation(
            "IAM",
            ServiceDocumentation(
                service_name="IAM",
                main_docs_url="https://docs.aws.amazon.com/iam/",
                pricing_url="https://aws.amazon.com/iam/pricing/",
                best_practices_url="https://docs.aws.amazon.com/iam/latest/userguide/best-practices.html",
                faq_url="https://aws.amazon.com/iam/faqs/"
            ),
            DecisionDomain.SECURITY_IAM
        )

        self._add_service_documentation(
            "Cognito",
            ServiceDocumentation(
                service_name="Cognito",
                main_docs_url="https://docs.aws.amazon.com/cognito/",
                pricing_url="https://aws.amazon.com/cognito/pricing/",
                best_practices_url="https://docs.aws.amazon.com/cognito/latest/developerguide/cognito-user-pools-security-best-practices.html",
                faq_url="https://aws.amazon.com/cognito/faqs/"
            ),
            DecisionDomain.SECURITY_IAM
        )

        # Application Architecture Services
        self._add_service_documentation(
            "API Gateway",
            ServiceDocumentation(
                service_name="API Gateway",
                main_docs_url="https://docs.aws.amazon.com/apigateway/",
                pricing_url="https://aws.amazon.com/api-gateway/pricing/",
                best_practices_url="https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-basic-concept.html",
                faq_url="https://aws.amazon.com/api-gateway/faqs/"
            ),
            DecisionDomain.APPLICATION_ARCHITECTURE
        )

        self._add_service_documentation(
            "SQS",
            ServiceDocumentation(
                service_name="SQS",
                main_docs_url="https://docs.aws.amazon.com/sqs/",
                pricing_url="https://aws.amazon.com/sqs/pricing/",
                best_practices_url="https://docs.aws.amazon.com/sqs/latest/dg/sqs-best-practices.html",
                faq_url="https://aws.amazon.com/sqs/faqs/"
            ),
            DecisionDomain.APPLICATION_ARCHITECTURE
        )

        # Cost Optimization Services (reuse existing services)
        self._add_service_documentation(
            "S3",
            self._service_docs["S3"],  # Reuse existing S3 documentation
            DecisionDomain.COST_OPTIMIZATION
        )

        self._add_service_documentation(
            "Lambda",
            self._service_docs["Lambda"],  # Reuse existing Lambda documentation
            DecisionDomain.COST_OPTIMIZATION
        )

        # Scalability Strategy Services (reuse existing services)
        self._add_service_documentation(
            "EC2",
            self._service_docs["EC2"],  # Reuse existing EC2 documentation
            DecisionDomain.SCALABILITY_STRATEGY
        )

        self._add_service_documentation(
            "DynamoDB",
            self._service_docs["DynamoDB"],  # Reuse existing DynamoDB documentation
            DecisionDomain.SCALABILITY_STRATEGY
        )

        # Reliability & DR Services (reuse existing services)
        self._add_service_documentation(
            "RDS",
            self._service_docs["RDS"],  # Reuse existing RDS documentation
            DecisionDomain.RELIABILITY_DR
        )

        self._add_service_documentation(
            "S3",
            self._service_docs["S3"],  # Reuse existing S3 documentation
            DecisionDomain.RELIABILITY_DR
        )

        # Migration Strategy Services (reuse existing services)
        self._add_service_documentation(
            "EC2",
            self._service_docs["EC2"],  # Reuse existing EC2 documentation
            DecisionDomain.MIGRATION_STRATEGY
        )

        self._add_service_documentation(
            "RDS",
            self._service_docs["RDS"],  # Reuse existing RDS documentation
            DecisionDomain.MIGRATION_STRATEGY
        )

        # Initialize pricing details
        self._initialize_pricing_details()
        
        # Initialize service limitations
        self._initialize_service_limitations()
        
        # Mark all initialized services as current
        self._current_services.update(self._service_docs.keys())
        
        # Add some deprecated services for testing
        self._deprecated_services.update([
            "SimpleDB",  # Deprecated NoSQL database
            "CloudSearch"  # Deprecated search service
        ])

    def _add_service_documentation(self, service_name: str, docs: ServiceDocumentation, domain: DecisionDomain):
        """Add service documentation and categorize by domain."""
        self._service_docs[service_name] = docs
        
        if domain not in self._domain_services:
            self._domain_services[domain] = set()
        self._domain_services[domain].add(service_name)

    def _initialize_pricing_details(self):
        """Initialize pricing details for AWS services."""
        
        self._pricing_details["EC2"] = PricingDetails(
            service_name="EC2",
            pricing_model="Pay-as-you-go with multiple pricing options",
            cost_factors=[
                "Instance type and size",
                "Operating system",
                "Region",
                "Usage duration",
                "Data transfer"
            ],
            hidden_costs=[
                "EBS storage costs",
                "Data transfer between AZs",
                "Elastic IP addresses when not attached",
                "Load balancer costs",
                "CloudWatch detailed monitoring"
            ],
            free_tier_eligible=True,
            pricing_url="https://aws.amazon.com/ec2/pricing/"
        )

        self._pricing_details["Lambda"] = PricingDetails(
            service_name="Lambda",
            pricing_model="Pay per request and compute time",
            cost_factors=[
                "Number of requests",
                "Duration of execution",
                "Memory allocation",
                "Architecture (x86 vs ARM)"
            ],
            hidden_costs=[
                "Data transfer costs",
                "VPC ENI costs when using VPC",
                "CloudWatch logs storage",
                "X-Ray tracing costs"
            ],
            free_tier_eligible=True,
            pricing_url="https://aws.amazon.com/lambda/pricing/"
        )

        self._pricing_details["S3"] = PricingDetails(
            service_name="S3",
            pricing_model="Pay for storage, requests, and data transfer",
            cost_factors=[
                "Storage class",
                "Amount of data stored",
                "Number of requests",
                "Data transfer volume",
                "Region"
            ],
            hidden_costs=[
                "Request costs for frequent access patterns",
                "Data retrieval costs for infrequent access classes",
                "Cross-region replication costs",
                "CloudFront distribution costs",
                "Lifecycle transition costs"
            ],
            free_tier_eligible=True,
            pricing_url="https://aws.amazon.com/s3/pricing/"
        )

        self._pricing_details["RDS"] = PricingDetails(
            service_name="RDS",
            pricing_model="Pay for instance hours, storage, and I/O",
            cost_factors=[
                "Instance class and size",
                "Database engine",
                "Storage type and amount",
                "Multi-AZ deployment",
                "Backup storage"
            ],
            hidden_costs=[
                "Backup storage beyond free allocation",
                "Data transfer costs",
                "Enhanced monitoring costs",
                "Performance Insights costs",
                "Cross-region automated backups"
            ],
            free_tier_eligible=True,
            pricing_url="https://aws.amazon.com/rds/pricing/"
        )

        self._pricing_details["DynamoDB"] = PricingDetails(
            service_name="DynamoDB",
            pricing_model="Pay per request or provisioned capacity",
            cost_factors=[
                "Read/write capacity units or requests",
                "Storage amount",
                "Global tables replication",
                "Backup and restore",
                "Streams"
            ],
            hidden_costs=[
                "Global Secondary Index costs",
                "DynamoDB Streams costs",
                "Point-in-time recovery costs",
                "Global tables cross-region replication",
                "DynamoDB Accelerator (DAX) costs"
            ],
            free_tier_eligible=True,
            pricing_url="https://aws.amazon.com/dynamodb/pricing/"
        )

        self._pricing_details["ECS"] = PricingDetails(
            service_name="ECS",
            pricing_model="No additional charges for ECS, pay for underlying resources",
            cost_factors=[
                "EC2 instances or Fargate tasks",
                "EBS volumes for storage",
                "Data transfer",
                "Load balancer usage"
            ],
            hidden_costs=[
                "CloudWatch logs storage",
                "Application Load Balancer costs",
                "NAT Gateway costs for private subnets",
                "EBS snapshot costs",
                "Container image storage in ECR"
            ],
            free_tier_eligible=False,
            pricing_url="https://aws.amazon.com/ecs/pricing/"
        )

        self._pricing_details["EKS"] = PricingDetails(
            service_name="EKS",
            pricing_model="Pay per cluster hour plus underlying resources",
            cost_factors=[
                "EKS cluster management fee",
                "EC2 instances or Fargate pods",
                "EBS volumes for storage",
                "Data transfer",
                "Load balancer usage"
            ],
            hidden_costs=[
                "CloudWatch logs and monitoring",
                "Application Load Balancer costs",
                "NAT Gateway costs for private subnets",
                "EBS snapshot costs",
                "Container image storage in ECR",
                "Add-on costs (AWS Load Balancer Controller, etc.)"
            ],
            free_tier_eligible=False,
            pricing_url="https://aws.amazon.com/eks/pricing/"
        )

        self._pricing_details["EBS"] = PricingDetails(
            service_name="EBS",
            pricing_model="Pay for provisioned storage and IOPS",
            cost_factors=[
                "Volume type (gp3, gp2, io2, io1, st1, sc1)",
                "Provisioned storage amount",
                "Provisioned IOPS (for io1/io2)",
                "Throughput (for gp3)",
                "Snapshot storage"
            ],
            hidden_costs=[
                "Snapshot storage costs",
                "Cross-region snapshot copy costs",
                "Fast Snapshot Restore costs",
                "Data transfer costs for cross-AZ access"
            ],
            free_tier_eligible=True,
            pricing_url="https://aws.amazon.com/ebs/pricing/"
        )

        self._pricing_details["EFS"] = PricingDetails(
            service_name="EFS",
            pricing_model="Pay for storage used and throughput",
            cost_factors=[
                "Storage class (Standard, Infrequent Access)",
                "Amount of data stored",
                "Throughput mode (Provisioned vs Bursting)",
                "Data transfer"
            ],
            hidden_costs=[
                "Provisioned throughput costs",
                "Cross-region replication costs",
                "Backup storage costs",
                "Mount target costs in multiple AZs"
            ],
            free_tier_eligible=True,
            pricing_url="https://aws.amazon.com/efs/pricing/"
        )

        self._pricing_details["VPC"] = PricingDetails(
            service_name="VPC",
            pricing_model="No charge for VPC itself, pay for associated resources",
            cost_factors=[
                "NAT Gateway usage",
                "VPN connections",
                "Data transfer",
                "Elastic IP addresses"
            ],
            hidden_costs=[
                "NAT Gateway data processing charges",
                "Cross-AZ data transfer costs",
                "VPC Endpoint costs",
                "Transit Gateway costs"
            ],
            free_tier_eligible=True,
            pricing_url="https://aws.amazon.com/vpc/pricing/"
        )

        self._pricing_details["CloudFront"] = PricingDetails(
            service_name="CloudFront",
            pricing_model="Pay for data transfer and requests",
            cost_factors=[
                "Data transfer out",
                "HTTP/HTTPS requests",
                "Geographic region",
                "SSL certificate usage"
            ],
            hidden_costs=[
                "Origin request costs",
                "Real-time logs costs",
                "Field-level encryption costs",
                "Lambda@Edge execution costs"
            ],
            free_tier_eligible=True,
            pricing_url="https://aws.amazon.com/cloudfront/pricing/"
        )

        self._pricing_details["Route53"] = PricingDetails(
            service_name="Route53",
            pricing_model="Pay for hosted zones and DNS queries",
            cost_factors=[
                "Hosted zones",
                "DNS queries",
                "Health checks",
                "Domain registration"
            ],
            hidden_costs=[
                "Health check costs",
                "Geolocation routing costs",
                "Latency-based routing costs",
                "Resolver query costs"
            ],
            free_tier_eligible=False,
            pricing_url="https://aws.amazon.com/route53/pricing/"
        )

        self._pricing_details["IAM"] = PricingDetails(
            service_name="IAM",
            pricing_model="No charge for IAM users, groups, roles, and policies",
            cost_factors=[
                "No base charges",
                "AWS STS API calls (minimal cost)"
            ],
            hidden_costs=[
                "CloudTrail logging costs for IAM events",
                "AWS Config costs for IAM resource tracking"
            ],
            free_tier_eligible=True,
            pricing_url="https://aws.amazon.com/iam/pricing/"
        )

        self._pricing_details["Cognito"] = PricingDetails(
            service_name="Cognito",
            pricing_model="Pay per monthly active user",
            cost_factors=[
                "Monthly active users",
                "SMS messages for MFA",
                "SAML/OIDC federation",
                "Advanced security features"
            ],
            hidden_costs=[
                "SMS costs for phone verification",
                "Lambda trigger execution costs",
                "Custom domain certificate costs",
                "Advanced security feature costs"
            ],
            free_tier_eligible=True,
            pricing_url="https://aws.amazon.com/cognito/pricing/"
        )

        self._pricing_details["API Gateway"] = PricingDetails(
            service_name="API Gateway",
            pricing_model="Pay per API call and data transfer",
            cost_factors=[
                "API calls",
                "Data transfer out",
                "Caching (if enabled)",
                "WebSocket connections"
            ],
            hidden_costs=[
                "CloudWatch logs costs",
                "X-Ray tracing costs",
                "Custom domain certificate costs",
                "WAF integration costs"
            ],
            free_tier_eligible=True,
            pricing_url="https://aws.amazon.com/api-gateway/pricing/"
        )

        self._pricing_details["SQS"] = PricingDetails(
            service_name="SQS",
            pricing_model="Pay per request",
            cost_factors=[
                "Number of requests",
                "Data transfer",
                "Message size"
            ],
            hidden_costs=[
                "Dead letter queue costs",
                "Long polling costs",
                "FIFO queue additional charges",
                "Cross-region data transfer"
            ],
            free_tier_eligible=True,
            pricing_url="https://aws.amazon.com/sqs/pricing/"
        )

    def _initialize_service_limitations(self):
        """Initialize service limitations with documentation references."""
        
        self._service_limitations["EC2"] = [
            Limitation(
                description="Instance limits per region (default 20 On-Demand instances)",
                documentation_url="https://docs.aws.amazon.com/ec2/latest/userguide/ec2-resource-limits.html",
                category="scaling"
            ),
            Limitation(
                description="EBS volume limits (5,000 volumes per region)",
                documentation_url="https://docs.aws.amazon.com/ebs/latest/userguide/ebs-resource-quotas.html",
                category="storage"
            )
        ]

        self._service_limitations["Lambda"] = [
            Limitation(
                description="15-minute maximum execution timeout",
                documentation_url="https://docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.html",
                category="performance"
            ),
            Limitation(
                description="10 GB maximum memory allocation",
                documentation_url="https://docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.html",
                category="performance"
            ),
            Limitation(
                description="1,000 concurrent executions per region (default)",
                documentation_url="https://docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.html",
                category="scaling"
            )
        ]

        self._service_limitations["S3"] = [
            Limitation(
                description="5 TB maximum object size",
                documentation_url="https://docs.aws.amazon.com/s3/latest/userguide/qfacts.html",
                category="storage"
            ),
            Limitation(
                description="100 buckets per account (default)",
                documentation_url="https://docs.aws.amazon.com/s3/latest/userguide/BucketRestrictions.html",
                category="scaling"
            )
        ]

        self._service_limitations["RDS"] = [
            Limitation(
                description="Maximum DB instance storage varies by engine (64 TiB for most)",
                documentation_url="https://docs.aws.amazon.com/rds/latest/userguide/CHAP_Limits.html",
                category="storage"
            ),
            Limitation(
                description="40 DB instances per account (default)",
                documentation_url="https://docs.aws.amazon.com/rds/latest/userguide/CHAP_Limits.html",
                category="scaling"
            )
        ]

        self._service_limitations["DynamoDB"] = [
            Limitation(
                description="400 KB maximum item size",
                documentation_url="https://docs.aws.amazon.com/dynamodb/latest/developerguide/Limits.html",
                category="storage"
            ),
            Limitation(
                description="40,000 read/write capacity units per table (default)",
                documentation_url="https://docs.aws.amazon.com/dynamodb/latest/developerguide/Limits.html",
                category="performance"
            )
        ]

        self._service_limitations["VPC"] = [
            Limitation(
                description="5 VPCs per region (default)",
                documentation_url="https://docs.aws.amazon.com/vpc/latest/userguide/amazon-vpc-limits.html",
                category="scaling"
            ),
            Limitation(
                description="200 subnets per VPC",
                documentation_url="https://docs.aws.amazon.com/vpc/latest/userguide/amazon-vpc-limits.html",
                category="scaling"
            )
        ]

        self._service_limitations["CloudFront"] = [
            Limitation(
                description="200 distributions per account (default)",
                documentation_url="https://docs.aws.amazon.com/cloudfront/latest/developerguide/cloudfront-limits.html",
                category="scaling"
            ),
            Limitation(
                description="25 origins per distribution",
                documentation_url="https://docs.aws.amazon.com/cloudfront/latest/developerguide/cloudfront-limits.html",
                category="scaling"
            )
        ]

        self._service_limitations["Route53"] = [
            Limitation(
                description="500 hosted zones per account (default)",
                documentation_url="https://docs.aws.amazon.com/route53/latest/developerguide/DNSLimitations.html",
                category="scaling"
            ),
            Limitation(
                description="10,000 records per hosted zone",
                documentation_url="https://docs.aws.amazon.com/route53/latest/developerguide/DNSLimitations.html",
                category="scaling"
            )
        ]

        self._service_limitations["IAM"] = [
            Limitation(
                description="5,000 users per account (default)",
                documentation_url="https://docs.aws.amazon.com/iam/latest/userguide/reference_iam-quotas.html",
                category="scaling"
            ),
            Limitation(
                description="300 groups per account",
                documentation_url="https://docs.aws.amazon.com/iam/latest/userguide/reference_iam-quotas.html",
                category="scaling"
            )
        ]

        self._service_limitations["Cognito"] = [
            Limitation(
                description="40 requests per second per user pool (default)",
                documentation_url="https://docs.aws.amazon.com/cognito/latest/developerguide/limits.html",
                category="performance"
            ),
            Limitation(
                description="25 MB maximum size for user attributes",
                documentation_url="https://docs.aws.amazon.com/cognito/latest/developerguide/limits.html",
                category="storage"
            )
        ]

        self._service_limitations["API Gateway"] = [
            Limitation(
                description="10,000 requests per second (default)",
                documentation_url="https://docs.aws.amazon.com/apigateway/latest/developerguide/limits.html",
                category="performance"
            ),
            Limitation(
                description="10 MB maximum payload size",
                documentation_url="https://docs.aws.amazon.com/apigateway/latest/developerguide/limits.html",
                category="storage"
            )
        ]

        self._service_limitations["SQS"] = [
            Limitation(
                description="256 KB maximum message size",
                documentation_url="https://docs.aws.amazon.com/sqs/latest/dg/sqs-quotas.html",
                category="storage"
            ),
            Limitation(
                description="120,000 in-flight messages per queue",
                documentation_url="https://docs.aws.amazon.com/sqs/latest/dg/sqs-quotas.html",
                category="performance"
            )
        ]

    def get_service_docs(self, service_name: str) -> Optional[ServiceDocumentation]:
        """
        Get documentation references for a specific AWS service.
        
        Args:
            service_name: Name of the AWS service
            
        Returns:
            ServiceDocumentation object or None if service not found
        """
        return self._service_docs.get(service_name)

    def get_pricing_info(self, service_name: str) -> Optional[PricingDetails]:
        """
        Get pricing information for a specific AWS service.
        
        Args:
            service_name: Name of the AWS service
            
        Returns:
            PricingDetails object or None if service not found
        """
        return self._pricing_details.get(service_name)

    def get_limitations(self, service_name: str) -> List[Limitation]:
        """
        Get documented limitations for a specific AWS service.
        
        Args:
            service_name: Name of the AWS service
            
        Returns:
            List of Limitation objects
        """
        return self._service_limitations.get(service_name, [])

    def get_missing_information_message(self) -> str:
        """
        Get the standardized message for when AWS documentation doesn't define something.
        
        Returns:
            Standardized message string as required by Requirements 1.2
        """
        return "AWS documentation does not explicitly define this"

    def handle_missing_service_info(self, service_name: str, info_type: str) -> str:
        """
        Handle cases where service information is not available in AWS documentation.
        
        Args:
            service_name: Name of the AWS service
            info_type: Type of information requested (e.g., 'pricing', 'limitations', 'best_practices')
            
        Returns:
            Either the requested information or the standardized missing information message
        """
        if info_type == 'pricing':
            pricing_info = self.get_pricing_info(service_name)
            if pricing_info is None:
                return self.get_missing_information_message()
            return f"Pricing information available at: {pricing_info.pricing_url}"
        
        elif info_type == 'limitations':
            limitations = self.get_limitations(service_name)
            if not limitations:
                return self.get_missing_information_message()
            return f"Found {len(limitations)} documented limitations"
        
        elif info_type == 'best_practices':
            docs = self.get_service_docs(service_name)
            if docs is None or docs.best_practices_url is None:
                return self.get_missing_information_message()
            return f"Best practices available at: {docs.best_practices_url}"
        
        elif info_type == 'documentation':
            docs = self.get_service_docs(service_name)
            if docs is None:
                return self.get_missing_information_message()
            return f"Documentation available at: {docs.main_docs_url}"
        
        else:
            # Unknown info type
            return self.get_missing_information_message()

    def validate_information_availability(self, service_name: str) -> Dict[str, bool]:
        """
        Validate what information is available for a service in AWS documentation.
        
        Args:
            service_name: Name of the AWS service
            
        Returns:
            Dictionary indicating availability of different information types
        """
        docs = self.get_service_docs(service_name)
        pricing = self.get_pricing_info(service_name)
        limitations = self.get_limitations(service_name)
        
        return {
            'documentation': docs is not None,
            'pricing': pricing is not None,
            'limitations': len(limitations) > 0,
            'best_practices': docs is not None and docs.best_practices_url is not None,
            'faq': docs is not None and docs.faq_url is not None,
            'whitepapers': docs is not None and len(docs.whitepaper_urls) > 0
        }

    def get_services_by_domain(self, domain: DecisionDomain) -> Set[str]:
        """
        Get all AWS services categorized under a specific decision domain.
        
        Args:
            domain: Decision domain to filter by
            
        Returns:
            Set of service names in the domain
        """
        return self._domain_services.get(domain, set())

    def is_service_current(self, service_name: str) -> bool:
        """
        Check if an AWS service is currently active (not deprecated).
        
        Args:
            service_name: Name of the AWS service
            
        Returns:
            True if service is current, False if deprecated or unknown
        """
        return service_name in self._current_services

    def is_service_deprecated(self, service_name: str) -> bool:
        """
        Check if an AWS service is deprecated.
        
        Args:
            service_name: Name of the AWS service
            
        Returns:
            True if service is deprecated, False otherwise
        """
        return service_name in self._deprecated_services

    def get_current_services(self) -> Set[str]:
        """
        Get all currently active AWS services.
        
        Returns:
            Set of current service names
        """
        return self._current_services.copy()

    def get_deprecated_services(self) -> Set[str]:
        """
        Get all deprecated AWS services.
        
        Returns:
            Set of deprecated service names
        """
        return self._deprecated_services.copy()

    def validate_currency(self) -> bool:
        """
        Validate that all service references are current.
        
        Returns:
            True if all services are current, False if any deprecated services found
        """
        # Check if any services in our mappings are deprecated
        for service_name in self._service_docs.keys():
            if self.is_service_deprecated(service_name):
                logger.warning(f"Deprecated service found in mappings: {service_name}")
                return False
        return True

    def filter_current_services(self, service_names: List[str]) -> List[str]:
        """
        Filter out deprecated AWS services from a list of service names.
        
        Args:
            service_names: List of AWS service names to filter
            
        Returns:
            List of service names that are currently active (not deprecated)
        """
        current_services = []
        for service_name in service_names:
            if self.is_service_current(service_name):
                current_services.append(service_name)
            elif self.is_service_deprecated(service_name):
                logger.info(f"Filtering out deprecated service: {service_name}")
            else:
                logger.warning(f"Unknown service status for: {service_name}")
        
        return current_services

    def validate_service_names(self, service_names: List[str]) -> Dict[str, str]:
        """
        Validate service names against current AWS catalog.
        
        Args:
            service_names: List of AWS service names to validate
            
        Returns:
            Dictionary mapping service names to their status:
            - 'current': Service is currently active
            - 'deprecated': Service is deprecated
            - 'unknown': Service is not in the catalog
        """
        validation_results = {}
        
        for service_name in service_names:
            if self.is_service_current(service_name):
                validation_results[service_name] = 'current'
            elif self.is_service_deprecated(service_name):
                validation_results[service_name] = 'deprecated'
            else:
                validation_results[service_name] = 'unknown'
        
        return validation_results

    def get_current_services_by_domain(self, domain: DecisionDomain) -> Set[str]:
        """
        Get all currently active AWS services for a specific decision domain.
        Filters out any deprecated services from the domain.
        
        Args:
            domain: Decision domain to filter by
            
        Returns:
            Set of current service names in the domain
        """
        all_services = self.get_services_by_domain(domain)
        current_services = set()
        
        for service_name in all_services:
            if self.is_service_current(service_name):
                current_services.add(service_name)
            else:
                logger.info(f"Excluding deprecated service {service_name} from domain {domain}")
        
        return current_services

    def validate_service_currency_for_domain(self, domain: DecisionDomain) -> bool:
        """
        Validate that all services in a domain are current (not deprecated).
        
        Args:
            domain: Decision domain to validate
            
        Returns:
            True if all services in domain are current, False otherwise
        """
        services = self.get_services_by_domain(domain)
        
        for service_name in services:
            if self.is_service_deprecated(service_name):
                logger.warning(f"Deprecated service {service_name} found in domain {domain}")
                return False
        
        return True

    def get_service_status_report(self) -> Dict[str, Dict[str, int]]:
        """
        Generate a comprehensive report of service currency status.
        
        Returns:
            Dictionary with status counts by domain and overall totals
        """
        report = {
            'overall': {
                'current': len(self._current_services),
                'deprecated': len(self._deprecated_services),
                'total': len(self._current_services) + len(self._deprecated_services)
            },
            'by_domain': {}
        }
        
        for domain in DecisionDomain:
            domain_services = self.get_services_by_domain(domain)
            current_count = sum(1 for s in domain_services if self.is_service_current(s))
            deprecated_count = sum(1 for s in domain_services if self.is_service_deprecated(s))
            
            report['by_domain'][domain.value] = {
                'current': current_count,
                'deprecated': deprecated_count,
                'total': len(domain_services)
            }
        
        return report

    def get_all_documentation_sources(self) -> List[str]:
        """
        Get all unique documentation URLs referenced in the system.
        
        Returns:
            List of unique documentation URLs
        """
        urls = set()
        
        for docs in self._service_docs.values():
            urls.add(docs.main_docs_url)
            urls.add(docs.pricing_url)
            if docs.best_practices_url:
                urls.add(docs.best_practices_url)
            if docs.faq_url:
                urls.add(docs.faq_url)
            urls.update(docs.whitepaper_urls)
        
        for limitations in self._service_limitations.values():
            for limitation in limitations:
                urls.add(limitation.documentation_url)
        
        return sorted(list(urls))