"""
Decision Engine for AWS Decision Referee
Core logic for processing user inputs and generating AWS service recommendations.
"""

from typing import Dict, List, Set, Optional
import logging
from dataclasses import dataclass

from models import (
    UserInput, AWSService, OptionAnalysis, DecisionResponse, 
    DecisionDomain, ProjectType, BudgetLevel, TrafficPattern,
    SkillLevel, LatencyLevel, OperationalPreference, GrowthPattern,
    CostModel, CostBreakdown, ComparisonMatrix, SteeringSummary
)
from documentation_mapper import DocumentationMapper
from input_validator import InputValidator, ValidationResult
from comparison_matrix import ComparisonMatrixGenerator

logger = logging.getLogger(__name__)


class DecisionEngine:
    """
    Core decision engine for processing user inputs and generating AWS service recommendations.
    Implements rule-based decision logic without randomness for deterministic behavior.
    """

    def __init__(self, documentation_mapper: Optional[DocumentationMapper] = None):
        """
        Initialize the decision engine.
        
        Args:
            documentation_mapper: Optional DocumentationMapper instance. If None, creates a new one.
        """
        self.documentation_mapper = documentation_mapper or DocumentationMapper()
        self.input_validator = InputValidator()
        self.comparison_generator = ComparisonMatrixGenerator()
        self._service_cache: Dict[str, AWSService] = {}
        self._initialize_service_cache()

    def _initialize_service_cache(self):
        """Initialize the internal cache of AWS services with their metadata."""
        
        # Get all current services from documentation mapper
        current_services = self.documentation_mapper.get_current_services()
        
        for service_name in current_services:
            service_docs = self.documentation_mapper.get_service_docs(service_name)
            pricing_info = self.documentation_mapper.get_pricing_info(service_name)
            limitations = self.documentation_mapper.get_limitations(service_name)
            
            if service_docs and pricing_info:
                # Create cost model from pricing info
                cost_model = CostModel(
                    pricing_model=pricing_info.pricing_model,
                    cost_factors=pricing_info.cost_factors,
                    hidden_costs=pricing_info.hidden_costs,
                    free_tier_eligible=pricing_info.free_tier_eligible
                )
                
                # Create AWS service object
                aws_service = self._create_aws_service(service_name, service_docs, cost_model, limitations)
                self._service_cache[service_name] = aws_service

    def _create_aws_service(self, service_name: str, docs, cost_model: CostModel, limitations) -> AWSService:
        """Create an AWSService object with predefined metadata."""
        
        # Service-specific metadata (based on official AWS documentation)
        service_metadata = {
            "EC2": {
                "category": "Compute",
                "description_beginner": "Virtual servers in the cloud that you can configure and manage like physical computers.",
                "description_advanced": "Scalable compute capacity with full control over the virtual computing environment, including choice of processor, storage, networking, operating system, and purchase model.",
                "advantages": [
                    "Complete control over the computing environment",
                    "Wide variety of instance types for different use cases",
                    "Integration with other AWS services",
                    "Flexible pricing models (On-Demand, Reserved, Spot)",
                    "Auto Scaling capabilities"
                ],
                "complexity_rating": 3
            },
            "Lambda": {
                "category": "Compute",
                "description_beginner": "Run code without managing servers. You upload your code and AWS runs it automatically.",
                "description_advanced": "Event-driven, serverless computing platform that runs code in response to events and automatically manages the underlying compute resources.",
                "advantages": [
                    "No server management required",
                    "Automatic scaling",
                    "Pay only for compute time consumed",
                    "Built-in fault tolerance",
                    "Integrates with many AWS services"
                ],
                "complexity_rating": 2
            },
            "ECS": {
                "category": "Compute",
                "description_beginner": "Run Docker containers without managing the underlying servers.",
                "description_advanced": "Fully managed container orchestration service that supports Docker containers and allows you to run applications on a managed cluster of Amazon EC2 instances.",
                "advantages": [
                    "Fully managed container orchestration",
                    "Integration with AWS services",
                    "Support for both EC2 and Fargate launch types",
                    "Built-in service discovery",
                    "Auto Scaling capabilities"
                ],
                "complexity_rating": 3
            },
            "EKS": {
                "category": "Compute",
                "description_beginner": "Managed Kubernetes service that runs Kubernetes applications without needing to install and operate your own Kubernetes control plane.",
                "description_advanced": "Fully managed Kubernetes service that provides a highly available and secure Kubernetes control plane across multiple AWS Availability Zones.",
                "advantages": [
                    "Fully managed Kubernetes control plane",
                    "High availability across multiple AZs",
                    "Integration with AWS services",
                    "Kubernetes ecosystem compatibility",
                    "Automatic updates and patching"
                ],
                "complexity_rating": 4
            },
            "S3": {
                "category": "Storage",
                "description_beginner": "Store and retrieve any amount of data from anywhere on the web. Like a hard drive in the cloud.",
                "description_advanced": "Object storage service offering industry-leading scalability, data availability, security, and performance with multiple storage classes for different use cases.",
                "advantages": [
                    "Virtually unlimited storage capacity",
                    "Multiple storage classes for cost optimization",
                    "High durability (99.999999999%)",
                    "Global accessibility",
                    "Rich ecosystem of integrations"
                ],
                "complexity_rating": 2
            },
            "EBS": {
                "category": "Storage",
                "description_beginner": "High-performance block storage for use with EC2 instances, like adding a hard drive to your virtual computer.",
                "description_advanced": "High-performance block storage service designed for use with Amazon EC2 for both throughput and transaction intensive workloads at any scale.",
                "advantages": [
                    "High performance and low latency",
                    "Multiple volume types for different use cases",
                    "Point-in-time snapshots",
                    "Encryption at rest and in transit",
                    "High availability within AZ"
                ],
                "complexity_rating": 2
            },
            "EFS": {
                "category": "Storage",
                "description_beginner": "Shared file storage that can be accessed by multiple EC2 instances simultaneously.",
                "description_advanced": "Fully managed, elastic, shared file system designed to be used with AWS Cloud services and on-premises resources.",
                "advantages": [
                    "Shared access across multiple instances",
                    "Automatic scaling",
                    "POSIX-compliant file system",
                    "Multiple performance modes",
                    "Integration with AWS services"
                ],
                "complexity_rating": 2
            },
            "RDS": {
                "category": "Database",
                "description_beginner": "Managed relational database service that handles database administration tasks for you.",
                "description_advanced": "Managed relational database service that provides cost-efficient, resizable capacity for industry-standard relational databases and manages common database administration tasks.",
                "advantages": [
                    "Automated backups and patching",
                    "Multi-AZ deployments for high availability",
                    "Read replicas for improved performance",
                    "Multiple database engines supported",
                    "Monitoring and metrics included"
                ],
                "complexity_rating": 2
            },
            "DynamoDB": {
                "category": "Database",
                "description_beginner": "Fast NoSQL database service that can handle any amount of data and serve any level of request traffic.",
                "description_advanced": "Fully managed, serverless, key-value NoSQL database designed to run high-performance applications at any scale with built-in security, backup and restore, and in-memory caching.",
                "advantages": [
                    "Single-digit millisecond performance",
                    "Automatic scaling",
                    "Built-in security features",
                    "Global tables for multi-region deployment",
                    "Serverless with on-demand pricing"
                ],
                "complexity_rating": 3
            },
            "VPC": {
                "category": "Networking",
                "description_beginner": "Virtual private cloud that lets you create your own isolated network within AWS.",
                "description_advanced": "Logically isolated section of the AWS Cloud where you can launch AWS resources in a virtual network that you define with complete control over your virtual networking environment.",
                "advantages": [
                    "Complete network isolation and security",
                    "Flexible IP addressing and subnetting",
                    "Multiple connectivity options",
                    "Integration with AWS services",
                    "Scalable network architecture"
                ],
                "complexity_rating": 3
            },
            "CloudFront": {
                "category": "Networking",
                "description_beginner": "Content delivery network that speeds up delivery of your websites and applications to users worldwide.",
                "description_advanced": "Global content delivery network service that securely delivers data, videos, applications, and APIs to customers globally with low latency and high transfer speeds.",
                "advantages": [
                    "Global edge locations for low latency",
                    "DDoS protection and security features",
                    "Integration with AWS services",
                    "Real-time metrics and logging",
                    "Cost-effective content delivery"
                ],
                "complexity_rating": 2
            },
            "Route53": {
                "category": "Networking",
                "description_beginner": "DNS service that routes users to your applications and websites using domain names.",
                "description_advanced": "Highly available and scalable cloud Domain Name System web service designed to route end users to Internet applications by translating names into IP addresses.",
                "advantages": [
                    "High availability and reliability",
                    "Health checks and failover",
                    "Integration with AWS services",
                    "Global anycast network",
                    "Advanced routing policies"
                ],
                "complexity_rating": 2
            },
            "IAM": {
                "category": "Security",
                "description_beginner": "Service that helps you securely control access to AWS resources by managing users and permissions.",
                "description_advanced": "Web service that helps you securely control access to AWS resources with fine-grained permissions, identity federation, and comprehensive auditing capabilities.",
                "advantages": [
                    "Fine-grained access control",
                    "Integration with all AWS services",
                    "Identity federation support",
                    "No additional charges",
                    "Comprehensive audit trail"
                ],
                "complexity_rating": 3
            },
            "Cognito": {
                "category": "Security",
                "description_beginner": "User authentication and authorization service that handles sign-up, sign-in, and access control for your applications.",
                "description_advanced": "Fully managed identity service that provides authentication, authorization, and user management for web and mobile applications with support for social and enterprise identity providers.",
                "advantages": [
                    "Fully managed user authentication",
                    "Social and enterprise identity providers",
                    "Multi-factor authentication",
                    "Scalable user directory",
                    "Mobile and web SDK support"
                ],
                "complexity_rating": 2
            },
            "API Gateway": {
                "category": "Application Integration",
                "description_beginner": "Service that makes it easy to create, publish, and manage APIs for your applications.",
                "description_advanced": "Fully managed service that makes it easy for developers to create, publish, maintain, monitor, and secure APIs at any scale with comprehensive request/response transformations and throttling.",
                "advantages": [
                    "Fully managed API lifecycle",
                    "Built-in security features",
                    "Request/response transformation",
                    "Monitoring and analytics",
                    "Multiple API types support"
                ],
                "complexity_rating": 2
            },
            "SQS": {
                "category": "Application Integration",
                "description_beginner": "Message queuing service that lets applications communicate by sending messages between components.",
                "description_advanced": "Fully managed message queuing service that enables you to decouple and scale microservices, distributed systems, and serverless applications with reliable message delivery.",
                "advantages": [
                    "Fully managed message queuing",
                    "High availability and durability",
                    "Automatic scaling",
                    "Dead letter queue support",
                    "Integration with AWS services"
                ],
                "complexity_rating": 2
            }
        }
        
        # Get metadata or use missing information message
        metadata = service_metadata.get(service_name)
        if metadata is None:
            # Use missing information message for unknown services
            missing_msg = self.documentation_mapper.get_missing_information_message()
            metadata = {
                "category": "Unknown",
                "description_beginner": missing_msg,
                "description_advanced": missing_msg,
                "advantages": [missing_msg],
                "complexity_rating": 3
            }
        
        # Extract limitations from documentation or use missing information message
        if limitations:
            limitation_descriptions = [limitation.description for limitation in limitations]
        else:
            limitation_descriptions = [self.documentation_mapper.get_missing_information_message()]
        
        return AWSService(
            name=service_name,
            category=metadata["category"],
            description_beginner=metadata["description_beginner"],
            description_advanced=metadata["description_advanced"],
            advantages=metadata["advantages"],
            limitations=limitation_descriptions,
            cost_model=cost_model,
            complexity_rating=metadata["complexity_rating"],
            documentation_urls=[docs.main_docs_url, docs.pricing_url] if docs else [self.documentation_mapper.get_missing_information_message()],
            current_status="active"
        )

    def process_request(self, user_inputs: Dict) -> DecisionResponse:
        """
        Process user inputs and generate AWS service recommendations.
        
        Args:
            user_inputs: Dictionary containing user input parameters
            
        Returns:
            DecisionResponse with options, comparison matrix, and steering summary
            
        Raises:
            ValueError: If inputs are invalid or missing required fields
        """
        try:
            # Validate user inputs first
            validation_result = self.input_validator.validate_inputs(user_inputs)
            if not validation_result.is_valid:
                error_response = self.input_validator.get_structured_error_response(validation_result)
                raise ValueError(f"Input validation failed: {error_response}")
            
            # Parse and validate user inputs
            parsed_inputs = self._parse_user_inputs(user_inputs)
            
            # Identify candidate services for the domain
            candidates = self.identify_candidates(parsed_inputs.decision_domain, user_inputs)
            
            # Apply filters based on user constraints
            filtered_services = self.apply_filters(candidates, user_inputs)
            
            # Ensure we have 2-4 options as required
            if len(filtered_services) < 2:
                # Add more services if we don't have enough
                filtered_services = self._ensure_minimum_options(filtered_services, candidates)
            elif len(filtered_services) > 4:
                # Limit to top 4 services
                filtered_services = filtered_services[:4]
            
            # Generate analysis for each option
            options = self._generate_option_analyses(filtered_services, parsed_inputs)
            
            # Create comparison matrix using the new generator
            comparison_matrix = self.comparison_generator.generate_comparison_matrix(options, parsed_inputs)
            
            # Generate steering summary
            steering_summary = self._create_steering_summary(options, parsed_inputs)
            
            # Collect documentation sources
            documentation_sources = self._collect_documentation_sources(filtered_services)
            
            return DecisionResponse(
                options=options,
                comparison_matrix=comparison_matrix,
                steering_summary=steering_summary,
                documentation_sources=documentation_sources
            )
            
        except Exception as e:
            logger.error(f"Error processing request: {str(e)}")
            raise ValueError(f"Failed to process request: {str(e)}")

    def identify_candidates(self, domain: DecisionDomain, constraints: Dict) -> List[AWSService]:
        """
        Identify AWS service candidates for the specified domain.
        
        Args:
            domain: Decision domain to filter by
            constraints: Additional constraints for filtering
            
        Returns:
            List of AWSService objects that belong to the domain
        """
        # Get services for the domain from documentation mapper
        domain_service_names = self.documentation_mapper.get_current_services_by_domain(domain)
        
        # Convert to AWSService objects
        candidates = []
        for service_name in domain_service_names:
            if service_name in self._service_cache:
                candidates.append(self._service_cache[service_name])
        
        logger.info(f"Identified {len(candidates)} candidates for domain {domain.value}")
        return candidates

    def apply_filters(self, candidates: List[AWSService], inputs: Dict) -> List[AWSService]:
        """
        Apply constraint-based filtering to service candidates.
        
        Args:
            candidates: List of candidate AWS services
            inputs: User input constraints
            
        Returns:
            Filtered list of AWS services matching constraints
        """
        filtered_services = []
        
        for service in candidates:
            if self._service_matches_constraints(service, inputs):
                filtered_services.append(service)
        
        # Sort by suitability (complexity rating and other factors)
        filtered_services.sort(key=lambda s: self._calculate_suitability_score(s, inputs), reverse=True)
        
        logger.info(f"Filtered to {len(filtered_services)} services after applying constraints")
        return filtered_services

    def _parse_user_inputs(self, user_inputs: Dict) -> UserInput:
        """Parse and validate user inputs into UserInput object."""
        try:
            return UserInput(
                decision_domain=DecisionDomain(user_inputs['decision_domain']),
                project_type=ProjectType(user_inputs['project_type']),
                budget_constraint=BudgetLevel(user_inputs['budget_constraint']),
                traffic_pattern=TrafficPattern(user_inputs['traffic_pattern']),
                team_skill_level=SkillLevel(user_inputs['team_skill_level']),
                latency_sensitivity=LatencyLevel(user_inputs['latency_sensitivity']),
                operational_preference=OperationalPreference(user_inputs['operational_preference']),
                growth_expectation=GrowthPattern(user_inputs['growth_expectation'])
            )
        except (KeyError, ValueError) as e:
            raise ValueError(f"Invalid user inputs: {str(e)}")

    def _service_matches_constraints(self, service: AWSService, inputs: Dict) -> bool:
        """Check if a service matches user constraints."""
        
        # Budget constraint filtering
        budget = inputs.get('budget_constraint')
        if budget == 'free_tier_only' and not service.cost_model.free_tier_eligible:
            return False
        
        # Skill level filtering
        skill_level = inputs.get('team_skill_level')
        if skill_level == 'beginner' and service.complexity_rating > 3:
            return False
        elif skill_level == 'intermediate' and service.complexity_rating > 4:
            return False
        
        # Operational preference filtering
        operational_pref = inputs.get('operational_preference')
        if operational_pref == 'fully_managed':
            # Prefer managed services (Lambda, RDS, DynamoDB, S3, EFS)
            managed_services = {'Lambda', 'RDS', 'DynamoDB', 'S3', 'EFS'}
            if service.name not in managed_services:
                return False
        elif operational_pref == 'full_control_required':
            # Prefer services with more control (EC2, EKS)
            control_services = {'EC2', 'EKS', 'EBS'}
            if service.name not in control_services:
                return False
        
        return True

    def _calculate_suitability_score(self, service: AWSService, inputs: Dict) -> float:
        """Calculate suitability score for a service based on user inputs."""
        score = 0.5  # Base score
        
        # Adjust based on skill level match
        skill_level = inputs.get('team_skill_level')
        if skill_level == 'beginner' and service.complexity_rating <= 2:
            score += 0.3
        elif skill_level == 'intermediate' and 2 <= service.complexity_rating <= 3:
            score += 0.3
        elif skill_level == 'advanced' and service.complexity_rating >= 3:
            score += 0.3
        
        # Adjust based on budget constraints
        budget = inputs.get('budget_constraint')
        if budget == 'free_tier_only' and service.cost_model.free_tier_eligible:
            score += 0.2
        elif budget in ['low', 'medium'] and service.cost_model.free_tier_eligible:
            score += 0.1
        
        return min(score, 1.0)  # Cap at 1.0

    def _ensure_minimum_options(self, filtered_services: List[AWSService], all_candidates: List[AWSService]) -> List[AWSService]:
        """Ensure we have at least 2 options by adding more services if needed."""
        if len(filtered_services) >= 2:
            return filtered_services
        
        # Add more services from candidates that weren't included
        additional_services = []
        for service in all_candidates:
            if service not in filtered_services:
                additional_services.append(service)
                if len(filtered_services) + len(additional_services) >= 2:
                    break
        
        return filtered_services + additional_services

    def generate_analysis(self, services: List[AWSService], inputs: UserInput) -> List[OptionAnalysis]:
        """
        Generate comprehensive analysis for each service option.
        
        This method creates detailed OptionAnalysis objects with beginner and advanced explanations,
        cost breakdowns with hidden costs identification, and common mistakes/anti-patterns.
        
        Args:
            services: List of AWS services to analyze
            inputs: User input context for personalized analysis
            
        Returns:
            List of OptionAnalysis objects with complete analysis
        """
        analyses = []
        
        for service in services:
            # Calculate suitability score using rule engine
            rule_engine = RuleEngine()
            suitability_score = rule_engine.evaluate_suitability(service, inputs.__dict__)
            
            # Create detailed cost breakdown with hidden costs
            cost_breakdown = self._create_detailed_cost_breakdown(service, inputs)
            
            # Get common mistakes and anti-patterns from rule engine
            common_mistakes = self._get_enhanced_common_mistakes(service.name, inputs)
            when_not_to_use = rule_engine.identify_anti_patterns(service, inputs.__dict__)
            
            # Format beginner and advanced explanations
            beginner_explanation = self._format_beginner_explanation(service, inputs)
            advanced_explanation = self._format_advanced_explanation(service, inputs)
            
            analysis = OptionAnalysis(
                service=service,
                suitability_score=suitability_score,
                cost_breakdown=cost_breakdown,
                common_mistakes=common_mistakes,
                when_not_to_use=when_not_to_use,
                beginner_explanation=beginner_explanation,
                advanced_explanation=advanced_explanation
            )
            
            analyses.append(analysis)
        
        return analyses

    def _generate_option_analyses(self, services: List[AWSService], inputs: UserInput) -> List[OptionAnalysis]:
        """Generate detailed analysis for each service option (legacy method)."""
        return self.generate_analysis(services, inputs)

    def _create_detailed_cost_breakdown(self, service: AWSService, inputs: UserInput) -> CostBreakdown:
        """
        Create detailed cost breakdown with hidden costs identification.
        
        Args:
            service: AWS service to analyze
            inputs: User context for personalized cost analysis
            
        Returns:
            CostBreakdown with comprehensive cost information
        """
        # Enhanced cost breakdown based on service and user context
        base_costs = []
        variable_costs = []
        hidden_costs = []
        
        # Service-specific cost analysis
        if service.name == "EC2":
            base_costs = ["Instance hours", "EBS storage"]
            variable_costs = ["Data transfer", "Additional EBS volumes", "Elastic IP addresses"]
            hidden_costs = ["NAT Gateway costs", "Load Balancer costs", "CloudWatch detailed monitoring"]
            
        elif service.name == "Lambda":
            base_costs = ["Request charges", "Duration charges"]
            variable_costs = ["Memory allocation", "Provisioned concurrency"]
            hidden_costs = ["VPC configuration costs", "CloudWatch Logs storage", "X-Ray tracing"]
            
        elif service.name == "RDS":
            base_costs = ["DB instance hours", "Storage"]
            variable_costs = ["Backup storage", "Data transfer", "IOPS"]
            hidden_costs = ["Multi-AZ deployment costs", "Read replica costs", "Enhanced monitoring"]
            
        elif service.name == "S3":
            base_costs = ["Storage", "Requests"]
            variable_costs = ["Data transfer", "Storage class transitions"]
            hidden_costs = ["Cross-region replication", "CloudFront distribution", "Transfer acceleration"]
            
        elif service.name == "DynamoDB":
            base_costs = ["Read/Write capacity units", "Storage"]
            variable_costs = ["On-demand pricing", "Global tables"]
            hidden_costs = ["DynamoDB Accelerator (DAX)", "Backup costs", "Streams"]
            
        else:
            # Fallback to service cost model
            base_costs = service.cost_model.cost_factors[:2] if len(service.cost_model.cost_factors) >= 2 else service.cost_model.cost_factors
            variable_costs = service.cost_model.cost_factors[2:] if len(service.cost_model.cost_factors) > 2 else []
            hidden_costs = service.cost_model.hidden_costs
        
        # Get context-aware cost optimization tips
        cost_optimization_tips = self._get_context_aware_cost_tips(service.name, inputs)
        
        return CostBreakdown(
            base_costs=base_costs,
            variable_costs=variable_costs,
            hidden_costs=hidden_costs,
            cost_optimization_tips=cost_optimization_tips
        )

    def _get_context_aware_cost_tips(self, service_name: str, inputs: UserInput) -> List[str]:
        """Get cost optimization tips based on user context."""
        base_tips = self._get_cost_optimization_tips(service_name)
        context_tips = []
        
        # Add context-specific tips based on user inputs
        if inputs.budget_constraint == BudgetLevel.FREE_TIER_ONLY:
            context_tips.append("Stay within free tier limits to avoid charges")
            context_tips.append("Monitor usage closely to prevent unexpected costs")
            
        elif inputs.budget_constraint == BudgetLevel.LOW:
            context_tips.append("Consider Reserved Instances for predictable workloads")
            context_tips.append("Use cost allocation tags for better tracking")
            
        if inputs.project_type == ProjectType.STUDENT_PROJECT:
            context_tips.append("Take advantage of AWS Educate credits if available")
            context_tips.append("Use AWS Cost Calculator to estimate expenses")
            
        elif inputs.project_type == ProjectType.STARTUP_MVP:
            context_tips.append("Start with minimal resources and scale as needed")
            context_tips.append("Consider AWS Activate credits for startups")
            
        if inputs.traffic_pattern == TrafficPattern.SPIKY:
            context_tips.append("Use auto-scaling to handle traffic spikes efficiently")
            context_tips.append("Consider serverless options for unpredictable loads")
            
        return base_tips + context_tips

    def _get_cost_optimization_tips(self, service_name: str) -> List[str]:
        """Get cost optimization tips for a specific service."""
        tips = {
            "EC2": [
                "Use Reserved Instances for predictable workloads",
                "Consider Spot Instances for fault-tolerant applications",
                "Right-size instances based on actual usage",
                "Use Auto Scaling to match capacity with demand"
            ],
            "Lambda": [
                "Optimize memory allocation to balance cost and performance",
                "Use ARM-based architecture for better price-performance",
                "Minimize cold starts with provisioned concurrency when needed",
                "Monitor and optimize function duration"
            ],
            "S3": [
                "Use appropriate storage classes for access patterns",
                "Implement lifecycle policies for automatic transitions",
                "Enable S3 Intelligent-Tiering for unknown access patterns",
                "Optimize request patterns to reduce costs"
            ],
            "RDS": [
                "Use Reserved Instances for production databases",
                "Choose appropriate instance sizes",
                "Optimize backup retention periods",
                "Consider Aurora Serverless for variable workloads"
            ],
            "DynamoDB": [
                "Use on-demand pricing for unpredictable workloads",
                "Optimize partition key design for even distribution",
                "Consider DynamoDB Accelerator (DAX) for read-heavy workloads",
                "Monitor and adjust read/write capacity units"
            ]
        }
        return tips.get(service_name, ["Refer to AWS Cost Optimization documentation"])

    def _get_enhanced_common_mistakes(self, service_name: str, inputs: UserInput) -> List[str]:
        """Get enhanced common mistakes based on user context."""
        base_mistakes = self._get_common_mistakes(service_name)
        context_mistakes = []
        
        # Add context-specific mistakes based on user inputs
        if inputs.team_skill_level == SkillLevel.BEGINNER:
            if service_name == "EC2":
                context_mistakes.append("Not understanding security group rules")
                context_mistakes.append("Forgetting to stop instances when not in use")
                
            elif service_name == "DynamoDB":
                context_mistakes.append("Not understanding partition key design")
                context_mistakes.append("Over-provisioning read/write capacity")
                
        if inputs.operational_preference == OperationalPreference.FULLY_MANAGED:
            if service_name == "EC2":
                context_mistakes.append("Choosing EC2 when managed alternatives exist")
                
        if inputs.budget_constraint == BudgetLevel.FREE_TIER_ONLY:
            context_mistakes.append("Not monitoring free tier usage limits")
            context_mistakes.append("Accidentally exceeding free tier thresholds")
            
        return base_mistakes + context_mistakes

    def _format_beginner_explanation(self, service: AWSService, inputs: UserInput) -> str:
        """Format beginner-friendly explanation with context."""
        base_explanation = service.description_beginner
        
        # Add context-specific guidance for beginners
        context_guidance = []
        
        if inputs.project_type == ProjectType.STUDENT_PROJECT:
            context_guidance.append("This service is commonly used in educational projects.")
            
        elif inputs.project_type == ProjectType.STARTUP_MVP:
            context_guidance.append("This service can help you build and launch your MVP quickly.")
            
        if inputs.team_skill_level == SkillLevel.BEGINNER:
            if service.complexity_rating <= 2:
                context_guidance.append("This service is beginner-friendly and easy to get started with.")
            else:
                context_guidance.append("This service has some complexity - consider starting with documentation and tutorials.")
                
        if context_guidance:
            return f"{base_explanation} {' '.join(context_guidance)}"
        else:
            return base_explanation

    def _format_advanced_explanation(self, service: AWSService, inputs: UserInput) -> str:
        """Format advanced explanation with technical details."""
        base_explanation = service.description_advanced
        
        # Add advanced technical considerations
        advanced_notes = []
        
        if inputs.latency_sensitivity == LatencyLevel.HIGH:
            if service.name == "Lambda":
                advanced_notes.append("Consider provisioned concurrency to minimize cold start latency.")
            elif service.name == "DynamoDB":
                advanced_notes.append("Use DynamoDB Accelerator (DAX) for microsecond latency.")
                
        if inputs.growth_expectation == GrowthPattern.RAPID_GROWTH:
            if service.name == "RDS":
                advanced_notes.append("Plan for read replicas and potential sharding strategies.")
            elif service.name == "EC2":
                advanced_notes.append("Design auto-scaling policies for rapid capacity changes.")
                
        if inputs.operational_preference == OperationalPreference.FULL_CONTROL_REQUIRED:
            if service.name == "EC2":
                advanced_notes.append("Full control over OS, networking, and security configurations.")
                
        if advanced_notes:
            return f"{base_explanation} {' '.join(advanced_notes)}"
        else:
            return base_explanation
        """Get cost optimization tips for a specific service."""
        tips = {
            "EC2": [
                "Use Reserved Instances for predictable workloads",
                "Consider Spot Instances for fault-tolerant applications",
                "Right-size instances based on actual usage",
                "Use Auto Scaling to match capacity with demand"
            ],
            "Lambda": [
                "Optimize memory allocation to balance cost and performance",
                "Use ARM-based architecture for better price-performance",
                "Minimize cold starts with provisioned concurrency when needed",
                "Monitor and optimize function duration"
            ],
            "S3": [
                "Use appropriate storage classes for access patterns",
                "Implement lifecycle policies for automatic transitions",
                "Enable S3 Intelligent-Tiering for unknown access patterns",
                "Optimize request patterns to reduce costs"
            ],
            "RDS": [
                "Use Reserved Instances for production databases",
                "Choose appropriate instance sizes",
                "Optimize backup retention periods",
                "Consider Aurora Serverless for variable workloads"
            ]
        }
        return tips.get(service_name, ["Refer to AWS Cost Optimization documentation"])

    def _get_common_mistakes(self, service_name: str) -> List[str]:
        """Get common mistakes for a specific service."""
        mistakes = {
            "EC2": [
                "Not using Auto Scaling for variable workloads",
                "Leaving instances running when not needed",
                "Not monitoring instance utilization",
                "Using inappropriate instance types for workload"
            ],
            "Lambda": [
                "Setting memory too high or too low",
                "Not handling cold starts properly",
                "Creating functions that run too long",
                "Not using environment variables for configuration"
            ],
            "S3": [
                "Not using appropriate storage classes",
                "Ignoring data transfer costs",
                "Not implementing proper access controls",
                "Not using lifecycle policies"
            ],
            "RDS": [
                "Not enabling automated backups",
                "Not using Multi-AZ for production",
                "Inadequate monitoring setup",
                "Not optimizing database parameters"
            ]
        }
        return mistakes.get(service_name, ["Refer to AWS best practices documentation"])

    def _get_anti_patterns(self, service_name: str) -> List[str]:
        """Get anti-patterns (when not to use) for a specific service."""
        anti_patterns = {
            "EC2": [
                "For simple, stateless applications (consider Lambda instead)",
                "When you need automatic scaling without management overhead",
                "For short-running, event-driven tasks"
            ],
            "Lambda": [
                "For long-running processes (>15 minutes)",
                "When you need persistent local storage",
                "For applications requiring specific runtime environments"
            ],
            "S3": [
                "For high-frequency, low-latency data access",
                "When you need POSIX file system semantics",
                "For frequently changing small files"
            ],
            "RDS": [
                "When you need NoSQL capabilities",
                "For simple key-value storage needs",
                "When you require custom database engines"
            ]
        }
        return anti_patterns.get(service_name, ["Refer to AWS service limitations documentation"])

    def _create_comparison_matrix(self, options: List[OptionAnalysis], inputs: UserInput = None) -> ComparisonMatrix:
        """Create comparison matrix for the service options (legacy method)."""
        if inputs is None:
            # Fallback for legacy calls - create a minimal UserInput
            inputs = UserInput(
                decision_domain=DecisionDomain.COMPUTE,
                project_type=ProjectType.STARTUP_MVP,
                budget_constraint=BudgetLevel.MEDIUM,
                traffic_pattern=TrafficPattern.MEDIUM,
                team_skill_level=SkillLevel.INTERMEDIATE,
                latency_sensitivity=LatencyLevel.MEDIUM,
                operational_preference=OperationalPreference.SOME_OPERATIONS_OK,
                growth_expectation=GrowthPattern.STABLE
            )
        
        return self.comparison_generator.generate_comparison_matrix(options, inputs)

    def _create_steering_summary(self, options: List[OptionAnalysis], inputs: UserInput) -> SteeringSummary:
        """
        Create educational steering summary without declaring winners.
        
        Generates conditional guidance using "If your priority is X..." format,
        provides decision-making principles, and highlights key trade-offs
        between options without declaring any option as the winner.
        
        Args:
            options: List of analyzed AWS service options
            inputs: User input context for personalized guidance
            
        Returns:
            SteeringSummary with conditional guidance, principles, and trade-offs
        """
        steering_generator = SteeringSummaryGenerator()
        return steering_generator.generate_steering_summary(options, inputs)

    def _collect_documentation_sources(self, services: List[AWSService]) -> List[str]:
        """Collect all documentation sources used in the analysis."""
        sources = set()
        
        for service in services:
            sources.update(service.documentation_urls)
        
        return sorted(list(sources))


class SteeringSummaryGenerator:
    """
    Generator for educational steering summaries that provide decision guidance
    without declaring winners. Implements conditional guidance format and
    decision-making principles based on AWS Well-Architected Framework.
    """

    def __init__(self):
        """Initialize the steering summary generator with guidance templates."""
        self._priority_guidance_templates = self._initialize_priority_templates()
        self._decision_principles = self._initialize_decision_principles()
        self._trade_off_patterns = self._initialize_trade_off_patterns()

    def _initialize_priority_templates(self) -> Dict[str, Dict[str, str]]:
        """Initialize conditional guidance templates for different priorities."""
        return {
            "cost_optimization": {
                "Lambda": "If your priority is cost optimization for variable workloads, Lambda is usually preferred",
                "EC2": "If your priority is cost optimization for predictable workloads, EC2 with Reserved Instances is usually preferred",
                "S3": "If your priority is cost-effective storage with lifecycle management, S3 is usually preferred",
                "DynamoDB": "If your priority is cost-effective NoSQL with on-demand scaling, DynamoDB is usually preferred",
                "RDS": "If your priority is cost-effective managed databases, RDS is usually preferred"
            },
            "operational_simplicity": {
                "Lambda": "If your priority is minimal operational overhead, Lambda is usually preferred",
                "RDS": "If your priority is managed database operations, RDS is usually preferred",
                "S3": "If your priority is maintenance-free storage, S3 is usually preferred",
                "DynamoDB": "If your priority is serverless database operations, DynamoDB is usually preferred",
                "ECS": "If your priority is managed container orchestration, ECS is usually preferred"
            },
            "maximum_control": {
                "EC2": "If your priority is maximum control and flexibility, EC2 is usually preferred",
                "EKS": "If your priority is full Kubernetes control, EKS is usually preferred",
                "EBS": "If your priority is high-performance block storage control, EBS is usually preferred"
            },
            "high_performance": {
                "DynamoDB": "If your priority is single-digit millisecond performance, DynamoDB is usually preferred",
                "Lambda": "If your priority is event-driven performance, Lambda is usually preferred",
                "EC2": "If your priority is compute-intensive performance, EC2 is usually preferred",
                "EBS": "If your priority is high IOPS storage performance, EBS is usually preferred"
            },
            "scalability": {
                "Lambda": "If your priority is automatic scaling without management, Lambda is usually preferred",
                "DynamoDB": "If your priority is seamless database scaling, DynamoDB is usually preferred",
                "S3": "If your priority is virtually unlimited storage scaling, S3 is usually preferred",
                "ECS": "If your priority is container scaling with orchestration, ECS is usually preferred"
            },
            "simplicity_for_beginners": {
                "Lambda": "If your priority is getting started quickly with minimal complexity, Lambda is usually preferred",
                "S3": "If your priority is simple storage without server management, S3 is usually preferred",
                "RDS": "If your priority is database setup without administration, RDS is usually preferred"
            },
            "enterprise_features": {
                "RDS": "If your priority is enterprise database features and compliance, RDS is usually preferred",
                "EC2": "If your priority is enterprise-grade compute with full control, EC2 is usually preferred",
                "VPC": "If your priority is enterprise networking and security isolation, VPC is usually preferred"
            },
            "global_reach": {
                "CloudFront": "If your priority is global content delivery, CloudFront is usually preferred",
                "S3": "If your priority is global storage accessibility, S3 is usually preferred",
                "Route53": "If your priority is global DNS management, Route53 is usually preferred"
            }
        }

    def _initialize_decision_principles(self) -> List[str]:
        """Initialize core decision-making principles based on AWS Well-Architected Framework."""
        return [
            "Consider your team's expertise level when evaluating service complexity",
            "Evaluate total cost of ownership, including hidden costs and operational overhead",
            "Think about operational requirements and management preferences",
            "Consider current and future scalability needs based on growth patterns",
            "Assess security and compliance requirements for your use case",
            "Evaluate integration complexity with existing systems and workflows",
            "Consider the learning curve and time-to-value for your team",
            "Think about vendor lock-in implications and portability requirements",
            "Assess monitoring, logging, and troubleshooting capabilities",
            "Consider disaster recovery and business continuity requirements"
        ]

    def _initialize_trade_off_patterns(self) -> Dict[str, Dict[str, str]]:
        """Initialize trade-off patterns between different service combinations."""
        return {
            "compute_services": {
                "EC2_vs_Lambda": "Trade-off between control/flexibility (EC2) and operational simplicity (Lambda)",
                "EC2_vs_ECS": "Trade-off between infrastructure control (EC2) and container orchestration (ECS)",
                "ECS_vs_EKS": "Trade-off between AWS-managed containers (ECS) and Kubernetes ecosystem (EKS)",
                "Lambda_vs_ECS": "Trade-off between serverless simplicity (Lambda) and container flexibility (ECS)"
            },
            "storage_services": {
                "S3_vs_EBS": "Trade-off between object storage scalability (S3) and block storage performance (EBS)",
                "S3_vs_EFS": "Trade-off between object storage (S3) and shared file system access (EFS)",
                "EBS_vs_EFS": "Trade-off between single-instance performance (EBS) and multi-instance sharing (EFS)"
            },
            "database_services": {
                "RDS_vs_DynamoDB": "Trade-off between relational consistency (RDS) and NoSQL performance (DynamoDB)",
                "RDS_vs_EC2_Database": "Trade-off between managed operations (RDS) and full database control (EC2)",
                "DynamoDB_vs_DocumentDB": "Trade-off between key-value performance (DynamoDB) and document flexibility (DocumentDB)"
            },
            "networking_services": {
                "CloudFront_vs_ALB": "Trade-off between global caching (CloudFront) and regional load balancing (ALB)",
                "VPC_vs_Default": "Trade-off between network isolation (VPC) and setup simplicity (Default VPC)",
                "Route53_vs_External": "Trade-off between AWS integration (Route53) and DNS provider independence"
            }
        }

    def generate_steering_summary(self, options: List[OptionAnalysis], inputs: UserInput) -> SteeringSummary:
        """
        Generate comprehensive steering summary with conditional guidance.
        
        Args:
            options: List of analyzed AWS service options
            inputs: User input context for personalized guidance
            
        Returns:
            SteeringSummary with conditional guidance, principles, and trade-offs
        """
        # Generate conditional guidance based on user priorities and available options
        conditional_guidance = self._generate_conditional_guidance(options, inputs)
        
        # Select relevant decision principles based on user context
        decision_principles = self._select_relevant_principles(inputs)
        
        # Generate trade-off highlights between the available options
        trade_off_highlights = self._generate_trade_off_highlights(options, inputs)
        
        return SteeringSummary(
            conditional_guidance=conditional_guidance,
            decision_principles=decision_principles,
            trade_off_highlights=trade_off_highlights
        )

    def _generate_conditional_guidance(self, options: List[OptionAnalysis], inputs: UserInput) -> List[str]:
        """Generate conditional guidance statements for the available options."""
        guidance = []
        service_names = [option.service.name for option in options]
        
        # Determine user priorities based on inputs
        priorities = self._determine_user_priorities(inputs)
        
        # Generate guidance for each priority that has matching services
        for priority in priorities:
            if priority in self._priority_guidance_templates:
                priority_templates = self._priority_guidance_templates[priority]
                
                # Add guidance for services that match this priority
                for service_name in service_names:
                    if service_name in priority_templates:
                        guidance.append(priority_templates[service_name])
        
        # Add context-specific guidance based on user inputs
        context_guidance = self._generate_context_specific_guidance(options, inputs)
        guidance.extend(context_guidance)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_guidance = []
        for item in guidance:
            if item not in seen:
                seen.add(item)
                unique_guidance.append(item)
        
        return unique_guidance

    def _determine_user_priorities(self, inputs: UserInput) -> List[str]:
        """Determine user priorities based on their input selections."""
        priorities = []
        
        # Determine priorities based on operational preference
        if inputs.operational_preference == OperationalPreference.FULLY_MANAGED:
            priorities.append("operational_simplicity")
        elif inputs.operational_preference == OperationalPreference.FULL_CONTROL_REQUIRED:
            priorities.append("maximum_control")
        
        # Determine priorities based on budget constraint
        if inputs.budget_constraint in [BudgetLevel.FREE_TIER_ONLY, BudgetLevel.LOW]:
            priorities.append("cost_optimization")
        
        # Determine priorities based on skill level
        if inputs.team_skill_level == SkillLevel.BEGINNER:
            priorities.append("simplicity_for_beginners")
        
        # Determine priorities based on project type
        if inputs.project_type == ProjectType.ENTERPRISE_SYSTEM:
            priorities.append("enterprise_features")
        
        # Determine priorities based on traffic pattern
        if inputs.traffic_pattern == TrafficPattern.GLOBAL:
            priorities.append("global_reach")
        
        # Determine priorities based on growth expectation
        if inputs.growth_expectation == GrowthPattern.RAPID_GROWTH:
            priorities.append("scalability")
        
        # Determine priorities based on latency sensitivity
        if inputs.latency_sensitivity == LatencyLevel.HIGH:
            priorities.append("high_performance")
        
        # Always include cost optimization and operational simplicity as fallbacks
        if "cost_optimization" not in priorities:
            priorities.append("cost_optimization")
        if "operational_simplicity" not in priorities:
            priorities.append("operational_simplicity")
        
        return priorities

    def _generate_context_specific_guidance(self, options: List[OptionAnalysis], inputs: UserInput) -> List[str]:
        """Generate additional context-specific guidance based on user situation."""
        guidance = []
        
        # Add guidance based on project type
        if inputs.project_type == ProjectType.STUDENT_PROJECT:
            guidance.append("If your priority is learning AWS fundamentals, start with services that have extensive documentation and tutorials")
        elif inputs.project_type == ProjectType.STARTUP_MVP:
            guidance.append("If your priority is rapid development and deployment, consider services with minimal setup requirements")
        elif inputs.project_type == ProjectType.AI_ML_WORKLOAD:
            guidance.append("If your priority is machine learning workflows, consider services with built-in ML integrations")
        
        # Add guidance based on team skill level
        if inputs.team_skill_level == SkillLevel.BEGINNER:
            guidance.append("If your priority is avoiding operational complexity, consider fully managed services over self-managed alternatives")
        elif inputs.team_skill_level == SkillLevel.ADVANCED:
            guidance.append("If your priority is customization and optimization, consider services that provide more configuration options")
        
        # Add guidance based on growth expectations
        if inputs.growth_expectation == GrowthPattern.RAPID_GROWTH:
            guidance.append("If your priority is handling unpredictable scaling, consider services with automatic scaling capabilities")
        elif inputs.growth_expectation == GrowthPattern.STABLE:
            guidance.append("If your priority is predictable costs, consider services with reserved capacity pricing options")
        
        return guidance

    def _select_relevant_principles(self, inputs: UserInput) -> List[str]:
        """Select the most relevant decision principles based on user context."""
        # Start with core principles that are always relevant
        selected_principles = [
            "Consider your team's expertise level when evaluating service complexity",
            "Evaluate total cost of ownership, including hidden costs and operational overhead",
            "Think about operational requirements and management preferences"
        ]
        
        # Add context-specific principles
        if inputs.growth_expectation == GrowthPattern.RAPID_GROWTH:
            selected_principles.append("Consider current and future scalability needs based on growth patterns")
        
        if inputs.project_type == ProjectType.ENTERPRISE_SYSTEM:
            selected_principles.append("Assess security and compliance requirements for your use case")
            selected_principles.append("Consider disaster recovery and business continuity requirements")
        
        if inputs.team_skill_level == SkillLevel.BEGINNER:
            selected_principles.append("Consider the learning curve and time-to-value for your team")
        
        if inputs.operational_preference == OperationalPreference.FULL_CONTROL_REQUIRED:
            selected_principles.append("Think about vendor lock-in implications and portability requirements")
        
        # Always include monitoring principle for production workloads
        if inputs.project_type != ProjectType.STUDENT_PROJECT:
            selected_principles.append("Assess monitoring, logging, and troubleshooting capabilities")
        
        return selected_principles

    def _generate_trade_off_highlights(self, options: List[OptionAnalysis], inputs: UserInput) -> List[str]:
        """Generate trade-off highlights between the available options."""
        highlights = []
        
        if len(options) < 2:
            return highlights
        
        # Get service names for comparison
        service_names = [option.service.name for option in options]
        service_categories = [option.service.category for option in options]
        
        # Generate trade-offs based on service combinations
        for i in range(len(options)):
            for j in range(i + 1, len(options)):
                service1 = options[i].service.name
                service2 = options[j].service.name
                category1 = options[i].service.category
                category2 = options[j].service.category
                
                # Look for specific service pair trade-offs
                trade_off_key = f"{service1}_vs_{service2}"
                reverse_key = f"{service2}_vs_{service1}"
                
                # Check each category for matching trade-off patterns
                for category, patterns in self._trade_off_patterns.items():
                    if trade_off_key in patterns:
                        highlights.append(patterns[trade_off_key])
                        break
                    elif reverse_key in patterns:
                        highlights.append(patterns[reverse_key])
                        break
                
                # Generate generic trade-offs if no specific pattern found
                if not any(trade_off_key in patterns or reverse_key in patterns 
                          for patterns in self._trade_off_patterns.values()):
                    
                    # Generate trade-off based on complexity and management
                    complexity1 = options[i].service.complexity_rating
                    complexity2 = options[j].service.complexity_rating
                    
                    if complexity1 < complexity2:
                        highlights.append(f"Trade-off between simplicity ({service1}) and advanced features ({service2})")
                    elif complexity1 > complexity2:
                        highlights.append(f"Trade-off between advanced features ({service1}) and simplicity ({service2})")
                    else:
                        highlights.append(f"Trade-off between {service1} and {service2}: different approaches to similar capabilities")
        
        # Add context-specific trade-off insights
        context_highlights = self._generate_context_trade_offs(options, inputs)
        highlights.extend(context_highlights)
        
        # Remove duplicates and limit to most relevant
        unique_highlights = list(dict.fromkeys(highlights))  # Preserves order while removing duplicates
        return unique_highlights[:3]  # Limit to top 3 most relevant trade-offs

    def _generate_context_trade_offs(self, options: List[OptionAnalysis], inputs: UserInput) -> List[str]:
        """Generate context-specific trade-off insights."""
        highlights = []
        
        # Add budget-related trade-offs
        if inputs.budget_constraint == BudgetLevel.FREE_TIER_ONLY:
            free_tier_services = [opt.service.name for opt in options if opt.service.cost_model.free_tier_eligible]
            paid_services = [opt.service.name for opt in options if not opt.service.cost_model.free_tier_eligible]
            
            if free_tier_services and paid_services:
                highlights.append(f"Trade-off between free tier limitations ({', '.join(free_tier_services)}) and paid service capabilities ({', '.join(paid_services)})")
        
        # Add skill-level related trade-offs
        if inputs.team_skill_level == SkillLevel.BEGINNER:
            simple_services = [opt.service.name for opt in options if opt.service.complexity_rating <= 2]
            complex_services = [opt.service.name for opt in options if opt.service.complexity_rating > 2]
            
            if simple_services and complex_services:
                highlights.append(f"Trade-off between beginner-friendly services ({', '.join(simple_services)}) and feature-rich alternatives ({', '.join(complex_services)})")
        
        return highlights


class RuleEngine:
    """
    Rule engine for evaluating service suitability and identifying anti-patterns.
    Implements scoring logic based on AWS best practices and user requirements.
    """

    def __init__(self):
        """Initialize the rule engine with scoring rules."""
        self._suitability_rules = self._initialize_suitability_rules()
        self._anti_pattern_rules = self._initialize_anti_pattern_rules()
        self._complexity_rules = self._initialize_complexity_rules()

    def _initialize_suitability_rules(self) -> Dict[str, Dict]:
        """Initialize suitability scoring rules for each service."""
        return {
            "EC2": {
                "project_types": {
                    "enterprise_system": 0.9,
                    "saas_application": 0.8,
                    "internal_tool": 0.7,
                    "startup_mvp": 0.6,
                    "ai_ml_workload": 0.8,
                    "student_project": 0.4
                },
                "operational_preferences": {
                    "full_control_required": 0.9,
                    "some_operations_ok": 0.7,
                    "fully_managed": 0.3
                },
                "skill_levels": {
                    "advanced": 0.9,
                    "intermediate": 0.7,
                    "beginner": 0.4
                }
            },
            "Lambda": {
                "project_types": {
                    "startup_mvp": 0.9,
                    "saas_application": 0.8,
                    "internal_tool": 0.8,
                    "student_project": 0.9,
                    "ai_ml_workload": 0.7,
                    "enterprise_system": 0.6
                },
                "operational_preferences": {
                    "fully_managed": 0.9,
                    "some_operations_ok": 0.7,
                    "full_control_required": 0.3
                },
                "skill_levels": {
                    "beginner": 0.8,
                    "intermediate": 0.9,
                    "advanced": 0.8
                }
            },
            "RDS": {
                "project_types": {
                    "enterprise_system": 0.9,
                    "saas_application": 0.9,
                    "internal_tool": 0.8,
                    "startup_mvp": 0.7,
                    "ai_ml_workload": 0.6,
                    "student_project": 0.8
                },
                "operational_preferences": {
                    "fully_managed": 0.9,
                    "some_operations_ok": 0.8,
                    "full_control_required": 0.4
                },
                "skill_levels": {
                    "beginner": 0.8,
                    "intermediate": 0.9,
                    "advanced": 0.8
                }
            },
            "DynamoDB": {
                "project_types": {
                    "saas_application": 0.9,
                    "startup_mvp": 0.8,
                    "ai_ml_workload": 0.8,
                    "enterprise_system": 0.7,
                    "internal_tool": 0.6,
                    "student_project": 0.7
                },
                "operational_preferences": {
                    "fully_managed": 0.9,
                    "some_operations_ok": 0.7,
                    "full_control_required": 0.3
                },
                "skill_levels": {
                    "advanced": 0.8,
                    "intermediate": 0.7,
                    "beginner": 0.5
                }
            },
            "S3": {
                "project_types": {
                    "saas_application": 0.9,
                    "enterprise_system": 0.9,
                    "startup_mvp": 0.8,
                    "internal_tool": 0.8,
                    "ai_ml_workload": 0.8,
                    "student_project": 0.9
                },
                "operational_preferences": {
                    "fully_managed": 0.9,
                    "some_operations_ok": 0.8,
                    "full_control_required": 0.6
                },
                "skill_levels": {
                    "beginner": 0.9,
                    "intermediate": 0.9,
                    "advanced": 0.8
                }
            }
        }

    def _initialize_anti_pattern_rules(self) -> Dict[str, List[Dict]]:
        """Initialize anti-pattern detection rules."""
        return {
            "EC2": [
                {
                    "condition": {"operational_preference": "fully_managed"},
                    "reason": "EC2 requires significant operational overhead for management"
                },
                {
                    "condition": {"team_skill_level": "beginner", "project_type": "student_project"},
                    "reason": "EC2 complexity may be overwhelming for beginner students"
                }
            ],
            "Lambda": [
                {
                    "condition": {"latency_sensitivity": "high"},
                    "reason": "Lambda cold starts can impact latency-sensitive applications"
                },
                {
                    "condition": {"operational_preference": "full_control_required"},
                    "reason": "Lambda provides limited control over the runtime environment"
                }
            ],
            "DynamoDB": [
                {
                    "condition": {"team_skill_level": "beginner"},
                    "reason": "DynamoDB requires understanding of NoSQL design patterns"
                },
                {
                    "condition": {"budget_constraint": "free_tier_only"},
                    "reason": "DynamoDB costs can escalate quickly with high read/write volumes"
                }
            ],
            "RDS": [
                {
                    "condition": {"budget_constraint": "free_tier_only", "traffic_pattern": "high"},
                    "reason": "RDS costs increase significantly with high traffic patterns"
                }
            ]
        }

    def _initialize_complexity_rules(self) -> Dict[str, Dict]:
        """Initialize complexity scoring rules."""
        return {
            "setup_complexity": {
                "Lambda": 1,
                "S3": 1,
                "DynamoDB": 2,
                "RDS": 2,
                "ECS": 3,
                "EC2": 3,
                "EKS": 4
            },
            "operational_complexity": {
                "Lambda": 1,
                "S3": 1,
                "DynamoDB": 2,
                "RDS": 2,
                "ECS": 3,
                "EC2": 4,
                "EKS": 4
            },
            "learning_curve": {
                "S3": 1,
                "Lambda": 2,
                "RDS": 2,
                "EC2": 3,
                "DynamoDB": 3,
                "ECS": 4,
                "EKS": 5
            }
        }

    def evaluate_suitability(self, service: AWSService, context: Dict) -> float:
        """
        Evaluate suitability of a service for given context.
        
        Args:
            service: AWS service to evaluate
            context: User context including project type, skill level, etc.
            
        Returns:
            Suitability score between 0.0 and 1.0
        """
        service_name = service.name
        
        if service_name not in self._suitability_rules:
            return 0.5  # Default neutral score for unknown services
        
        rules = self._suitability_rules[service_name]
        total_score = 0.0
        weight_sum = 0.0
        
        # Evaluate project type match
        project_type = context.get('project_type')
        if project_type and project_type in rules.get('project_types', {}):
            score = rules['project_types'][project_type]
            total_score += score * 0.4  # 40% weight
            weight_sum += 0.4
        
        # Evaluate operational preference match
        operational_pref = context.get('operational_preference')
        if operational_pref and operational_pref in rules.get('operational_preferences', {}):
            score = rules['operational_preferences'][operational_pref]
            total_score += score * 0.3  # 30% weight
            weight_sum += 0.3
        
        # Evaluate skill level match
        skill_level = context.get('team_skill_level')
        if skill_level and skill_level in rules.get('skill_levels', {}):
            score = rules['skill_levels'][skill_level]
            total_score += score * 0.3  # 30% weight
            weight_sum += 0.3
        
        # Calculate weighted average, default to 0.5 if no rules matched
        if weight_sum > 0:
            return total_score / weight_sum
        else:
            return 0.5

    def identify_anti_patterns(self, service: AWSService, inputs: Dict) -> List[str]:
        """
        Identify anti-patterns for using a service in given context.
        
        Args:
            service: AWS service to evaluate
            inputs: User input context
            
        Returns:
            List of anti-pattern reasons
        """
        service_name = service.name
        anti_patterns = []
        
        if service_name not in self._anti_pattern_rules:
            return anti_patterns
        
        rules = self._anti_pattern_rules[service_name]
        
        for rule in rules:
            condition = rule['condition']
            reason = rule['reason']
            
            # Check if all conditions in the rule are met
            condition_met = True
            for key, expected_value in condition.items():
                if inputs.get(key) != expected_value:
                    condition_met = False
                    break
            
            if condition_met:
                anti_patterns.append(reason)
        
        return anti_patterns

    def calculate_complexity(self, service: AWSService, skill_level: str) -> Dict[str, int]:
        """
        Calculate complexity ratings for a service.
        
        Args:
            service: AWS service to evaluate
            skill_level: User's team skill level
            
        Returns:
            Dictionary with complexity ratings for different aspects
        """
        service_name = service.name
        complexity_ratings = {}
        
        # Get base complexity ratings
        for aspect, ratings in self._complexity_rules.items():
            base_rating = ratings.get(service_name, 3)  # Default to medium complexity
            
            # Adjust based on skill level
            if skill_level == "beginner":
                adjusted_rating = min(base_rating + 1, 5)  # Increase complexity for beginners
            elif skill_level == "advanced":
                adjusted_rating = max(base_rating - 1, 1)  # Decrease complexity for advanced users
            else:  # intermediate
                adjusted_rating = base_rating
            
            complexity_ratings[aspect] = adjusted_rating
        
        return complexity_ratings

    def get_complexity_explanation(self, service: AWSService, skill_level: str) -> str:
        """
        Get human-readable explanation of service complexity.
        
        Args:
            service: AWS service to evaluate
            skill_level: User's team skill level
            
        Returns:
            Human-readable complexity explanation
        """
        complexity = self.calculate_complexity(service, skill_level)
        
        # Calculate average complexity
        avg_complexity = sum(complexity.values()) / len(complexity)
        
        if avg_complexity <= 2:
            return f"Low complexity - suitable for {skill_level} teams with minimal AWS experience"
        elif avg_complexity <= 3:
            return f"Medium complexity - good fit for {skill_level} teams with some AWS experience"
        elif avg_complexity <= 4:
            return f"High complexity - requires {skill_level} teams with solid AWS experience"
        else:
            return f"Very high complexity - best suited for advanced teams with extensive AWS experience"