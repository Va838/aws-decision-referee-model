"""
Comparison Matrix Generator for AWS Decision Referee
Implements side-by-side comparison for AWS services with neutral presentation.
"""

from typing import List, Dict, Any
from dataclasses import dataclass

from models import (
    OptionAnalysis, ComparisonMatrix, ComparisonDimension, 
    AWSService, UserInput, SkillLevel, BudgetLevel
)


class ComparisonMatrixGenerator:
    """
    Generates comprehensive comparison matrices for AWS service options.
    Ensures neutral presentation without declaring winners.
    """

    def __init__(self):
        """Initialize the comparison matrix generator."""
        self._dimension_generators = {
            "Cost Model": self._generate_cost_model_comparison,
            "Scalability": self._generate_scalability_comparison,
            "Operational Complexity": self._generate_operational_complexity_comparison,
            "Performance Characteristics": self._generate_performance_comparison,
            "Reliability Model": self._generate_reliability_comparison,
            "Skill Requirement": self._generate_skill_requirement_comparison
        }

    def generate_comparison_matrix(self, options: List[OptionAnalysis], inputs: UserInput) -> ComparisonMatrix:
        """
        Generate comprehensive comparison matrix for service options.
        
        Args:
            options: List of analyzed AWS service options
            inputs: User input context for personalized comparisons
            
        Returns:
            ComparisonMatrix with all required dimensions
        """
        if not options:
            raise ValueError("Cannot generate comparison matrix with no options")
        
        service_names = [option.service.name for option in options]
        dimensions = []
        
        # Generate all required comparison dimensions
        for dimension_name, generator_func in self._dimension_generators.items():
            dimension = generator_func(options, inputs)
            dimensions.append(dimension)
        
        return ComparisonMatrix(
            dimensions=dimensions,
            service_names=service_names
        )

    def _generate_cost_model_comparison(self, options: List[OptionAnalysis], inputs: UserInput) -> ComparisonDimension:
        """Generate cost model comparison dimension."""
        values = {}
        
        for option in options:
            service = option.service
            cost_model = service.cost_model
            
            # Create neutral cost model description
            cost_description = f"{cost_model.pricing_model}"
            
            # Add free tier information if relevant
            if cost_model.free_tier_eligible:
                cost_description += " (Free tier available)"
            
            # Add context-specific cost notes
            if inputs.budget_constraint == BudgetLevel.FREE_TIER_ONLY:
                if not cost_model.free_tier_eligible:
                    cost_description += " - Charges apply immediately"
                else:
                    cost_description += " - Can start free"
            
            values[service.name] = cost_description
        
        return ComparisonDimension(
            name="Cost Model",
            values=values
        )

    def _generate_scalability_comparison(self, options: List[OptionAnalysis], inputs: UserInput) -> ComparisonDimension:
        """Generate scalability comparison dimension."""
        values = {}
        
        scalability_profiles = {
            "EC2": "Manual/Auto Scaling Groups - Horizontal and vertical scaling with configuration",
            "Lambda": "Automatic - Scales to zero, handles up to 1000 concurrent executions per region",
            "ECS": "Container-based - Auto scaling with service and cluster level controls",
            "EKS": "Kubernetes-native - Pod and node auto-scaling with advanced orchestration",
            "RDS": "Vertical scaling with read replicas - Some downtime for instance changes",
            "DynamoDB": "Automatic - Seamless scaling with on-demand or provisioned modes",
            "S3": "Virtually unlimited - Automatic scaling for storage and requests",
            "EBS": "Manual - Volume expansion without downtime, performance scaling available",
            "EFS": "Automatic - Elastic scaling with performance modes",
            "VPC": "Design-dependent - Scalability based on subnet and routing configuration",
            "CloudFront": "Global automatic - Edge location scaling worldwide",
            "Route53": "Automatic - DNS query scaling with health checks",
            "IAM": "No scaling limits - Policy and user management scales automatically",
            "Cognito": "Automatic - User pool scaling with configurable limits",
            "API Gateway": "Automatic - Request throttling and scaling controls",
            "SQS": "Automatic - Message queue scaling with configurable visibility"
        }
        
        for option in options:
            service_name = option.service.name
            scalability_desc = scalability_profiles.get(
                service_name, 
                "Refer to AWS documentation for scaling characteristics"
            )
            values[service_name] = scalability_desc
        
        return ComparisonDimension(
            name="Scalability",
            values=values
        )

    def _generate_operational_complexity_comparison(self, options: List[OptionAnalysis], inputs: UserInput) -> ComparisonDimension:
        """Generate operational complexity comparison dimension."""
        values = {}
        
        complexity_profiles = {
            "EC2": "High - OS management, patching, monitoring, security configuration required",
            "Lambda": "Low - Serverless, automatic scaling, built-in monitoring",
            "ECS": "Medium - Container orchestration, some infrastructure management",
            "EKS": "High - Kubernetes expertise required, cluster and node management",
            "RDS": "Low-Medium - Automated backups, patching, some configuration needed",
            "DynamoDB": "Low - Fully managed, automatic scaling and backups",
            "S3": "Low - Fully managed, lifecycle policies for optimization",
            "EBS": "Medium - Volume management, snapshot scheduling, performance tuning",
            "EFS": "Low - Fully managed, automatic scaling",
            "VPC": "Medium-High - Network design, security groups, routing configuration",
            "CloudFront": "Low-Medium - Distribution configuration, cache behavior setup",
            "Route53": "Low - DNS management with health check configuration",
            "IAM": "Medium - Policy design and management complexity",
            "Cognito": "Low-Medium - User pool configuration, identity provider setup",
            "API Gateway": "Low-Medium - API design, throttling, and monitoring setup",
            "SQS": "Low - Queue configuration and dead letter queue setup"
        }
        
        for option in options:
            service_name = option.service.name
            base_complexity = complexity_profiles.get(
                service_name,
                f"Medium - Complexity rating {option.service.complexity_rating}/5"
            )
            
            # Adjust description based on user skill level
            if inputs.team_skill_level == SkillLevel.BEGINNER:
                if option.service.complexity_rating >= 4:
                    base_complexity += " - Consider managed alternatives for beginners"
            elif inputs.team_skill_level == SkillLevel.ADVANCED:
                if option.service.complexity_rating <= 2:
                    base_complexity += " - May be simpler than needed for advanced teams"
            
            values[service_name] = base_complexity
        
        return ComparisonDimension(
            name="Operational Complexity",
            values=values
        )

    def _generate_performance_comparison(self, options: List[OptionAnalysis], inputs: UserInput) -> ComparisonDimension:
        """Generate performance characteristics comparison dimension."""
        values = {}
        
        performance_profiles = {
            "EC2": "Variable - Depends on instance type, network, and storage configuration",
            "Lambda": "Sub-second response - Cold starts may add 100ms-1s latency",
            "ECS": "Container performance - Depends on underlying EC2 or Fargate resources",
            "EKS": "Kubernetes performance - Container orchestration with networking overhead",
            "RDS": "Database optimized - Read replicas for read scaling, connection pooling",
            "DynamoDB": "Single-digit milliseconds - Consistent performance with DAX acceleration",
            "S3": "Throughput optimized - Multi-part uploads, transfer acceleration available",
            "EBS": "High IOPS available - gp3, io1, io2 volumes for performance workloads",
            "EFS": "Network file system - General Purpose and Max I/O performance modes",
            "VPC": "Network dependent - Placement groups and enhanced networking available",
            "CloudFront": "Global edge performance - Caching reduces origin load and latency",
            "Route53": "DNS resolution - Global anycast network for fast DNS responses",
            "IAM": "Authentication performance - Cached policies, eventual consistency model",
            "Cognito": "Identity performance - Token-based authentication with caching",
            "API Gateway": "API performance - Caching, throttling, and regional endpoints",
            "SQS": "Message throughput - Standard and FIFO queues with different guarantees"
        }
        
        for option in options:
            service_name = option.service.name
            perf_desc = performance_profiles.get(
                service_name,
                "Refer to AWS documentation for performance characteristics"
            )
            
            # Add latency-specific notes if user has high latency sensitivity
            if inputs.latency_sensitivity.value == "high":
                if service_name == "Lambda":
                    perf_desc += " - Consider provisioned concurrency for consistent latency"
                elif service_name == "DynamoDB":
                    perf_desc += " - DAX provides microsecond latency"
            
            values[service_name] = perf_desc
        
        return ComparisonDimension(
            name="Performance Characteristics",
            values=values
        )

    def _generate_reliability_comparison(self, options: List[OptionAnalysis], inputs: UserInput) -> ComparisonDimension:
        """Generate reliability model comparison dimension."""
        values = {}
        
        reliability_profiles = {
            "EC2": "AZ-level - Multi-AZ deployment recommended, EBS snapshots for backup",
            "Lambda": "Built-in fault tolerance - Automatic retry, dead letter queues",
            "ECS": "Service-level - Health checks, auto-replacement, multi-AZ deployment",
            "EKS": "Kubernetes resilience - Pod restart, node replacement, multi-AZ control plane",
            "RDS": "Multi-AZ available - Automated backups, point-in-time recovery",
            "DynamoDB": "99.999% availability - Multi-AZ replication, global tables",
            "S3": "99.999999999% durability - Cross-AZ replication, versioning available",
            "EBS": "AZ-level durability - Snapshots to S3, volume recovery options",
            "EFS": "Multi-AZ durability - Automatic replication across availability zones",
            "VPC": "Infrastructure resilience - Multi-AZ design, redundant networking",
            "CloudFront": "Global resilience - Multiple edge locations, origin failover",
            "Route53": "100% uptime SLA - Global anycast, health checks and failover",
            "IAM": "Global service - Multi-region replication, no single point of failure",
            "Cognito": "Multi-AZ - Automatic backup and recovery, global user pools",
            "API Gateway": "Multi-AZ - Automatic failover, throttling protection",
            "SQS": "Multi-AZ - Message durability, dead letter queue support"
        }
        
        for option in options:
            service_name = option.service.name
            reliability_desc = reliability_profiles.get(
                service_name,
                "Refer to AWS documentation for reliability characteristics"
            )
            values[service_name] = reliability_desc
        
        return ComparisonDimension(
            name="Reliability Model",
            values=values
        )

    def _generate_skill_requirement_comparison(self, options: List[OptionAnalysis], inputs: UserInput) -> ComparisonDimension:
        """Generate skill requirement comparison dimension."""
        values = {}
        
        skill_profiles = {
            "EC2": "System administration - Linux/Windows, networking, security configuration",
            "Lambda": "Application development - Event-driven programming, serverless patterns",
            "ECS": "Container knowledge - Docker, task definitions, service configuration",
            "EKS": "Kubernetes expertise - Container orchestration, YAML manifests, kubectl",
            "RDS": "Database basics - SQL, backup strategies, performance tuning",
            "DynamoDB": "NoSQL design - Partition keys, query patterns, eventual consistency",
            "S3": "Object storage concepts - Buckets, lifecycle policies, access patterns",
            "EBS": "Block storage - Volume types, snapshot management, performance optimization",
            "EFS": "File systems - POSIX permissions, mount targets, performance modes",
            "VPC": "Networking fundamentals - Subnets, routing, security groups, NACLs",
            "CloudFront": "CDN concepts - Caching strategies, distribution configuration",
            "Route53": "DNS management - Record types, health checks, routing policies",
            "IAM": "Security principles - Policies, roles, least privilege access",
            "Cognito": "Identity management - User pools, identity providers, JWT tokens",
            "API Gateway": "API design - REST/HTTP APIs, request/response transformation",
            "SQS": "Message queuing - Queue types, visibility timeout, dead letter queues"
        }
        
        for option in options:
            service_name = option.service.name
            skill_desc = skill_profiles.get(
                service_name,
                f"AWS fundamentals - Complexity level {option.service.complexity_rating}/5"
            )
            
            # Add skill level context
            complexity = option.service.complexity_rating
            if inputs.team_skill_level == SkillLevel.BEGINNER and complexity >= 4:
                skill_desc += " - Steep learning curve for beginners"
            elif inputs.team_skill_level == SkillLevel.ADVANCED and complexity <= 2:
                skill_desc += " - Straightforward for experienced teams"
            
            values[service_name] = skill_desc
        
        return ComparisonDimension(
            name="Skill Requirement",
            values=values
        )

    def validate_neutrality(self, comparison_matrix: ComparisonMatrix) -> bool:
        """
        Validate that the comparison matrix maintains neutrality.
        
        Args:
            comparison_matrix: The generated comparison matrix
            
        Returns:
            True if neutral, False if bias detected
        """
        # Check for winner-declaring language
        bias_phrases = [
            "is the best", "is best", "best option", "best choice", "best pricing", "best model",
            "is the worst", "is worst", "worst option", "worst choice", "worst pricing", "worst model",
            "is recommended", "we recommend", "recommended option",
            "should avoid", "avoid this", "don't use",
            "is the winner", "winner is", "clear winner",
            "is superior", "superior to", "better than",
            "is inferior", "inferior to", "worse than", "inferior pricing",
            "is optimal", "optimal choice", "most optimal", "optimal pricing",
            "is suboptimal", "suboptimal choice", "least optimal", "suboptimal pricing",
            "choose this", "select this", "go with this"
        ]
        
        # Allow neutral phrases that might contain bias words
        neutral_phrases = [
            "usually preferred", "typically preferred", "often preferred",
            "commonly preferred", "generally preferred", "frequently preferred",
            "pay-as-you-go", "pay-per-use", "pay-per-request"
        ]
        
        for dimension in comparison_matrix.dimensions:
            for service_name, value in dimension.values.items():
                value_lower = value.lower()
                
                # Check if any neutral phrases are present first
                has_neutral_phrase = any(phrase in value_lower for phrase in neutral_phrases)
                
                # If it has neutral phrases, be more lenient with bias detection
                if has_neutral_phrase:
                    # Only check for strong bias phrases
                    strong_bias_phrases = [
                        "is the best", "is best", "best option", "best choice",
                        "is recommended", "we recommend", "choose this", "select this"
                    ]
                    for bias_phrase in strong_bias_phrases:
                        if bias_phrase in value_lower:
                            return False
                else:
                    # Check for all bias phrases
                    for bias_phrase in bias_phrases:
                        if bias_phrase in value_lower:
                            return False
        
        return True

    def get_comparison_summary(self, comparison_matrix: ComparisonMatrix) -> Dict[str, Any]:
        """
        Generate a neutral summary of the comparison matrix.
        
        Args:
            comparison_matrix: The comparison matrix to summarize
            
        Returns:
            Dictionary with summary statistics and insights
        """
        summary = {
            "total_services": len(comparison_matrix.service_names),
            "comparison_dimensions": len(comparison_matrix.dimensions),
            "services_compared": comparison_matrix.service_names,
            "dimensions_analyzed": [dim.name for dim in comparison_matrix.dimensions]
        }
        
        return summary