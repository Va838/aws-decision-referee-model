"""
Core data models for AWS Decision Referee
Defines all data structures used throughout the application.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional
from enum import Enum


class DecisionDomain(Enum):
    """Available decision domains for AWS service selection."""
    COMPUTE = "compute"
    STORAGE = "storage"
    DATABASE = "database"
    NETWORKING = "networking"
    SECURITY_IAM = "security_iam"
    APPLICATION_ARCHITECTURE = "application_architecture"
    COST_OPTIMIZATION = "cost_optimization"
    SCALABILITY_STRATEGY = "scalability_strategy"
    RELIABILITY_DR = "reliability_dr"
    MIGRATION_STRATEGY = "migration_strategy"


class ProjectType(Enum):
    """Types of projects for context-aware recommendations."""
    STUDENT_PROJECT = "student_project"
    STARTUP_MVP = "startup_mvp"
    SAAS_APPLICATION = "saas_application"
    ENTERPRISE_SYSTEM = "enterprise_system"
    AI_ML_WORKLOAD = "ai_ml_workload"
    INTERNAL_TOOL = "internal_tool"


class BudgetLevel(Enum):
    """Budget constraint levels."""
    FREE_TIER_ONLY = "free_tier_only"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    NO_CONSTRAINT = "no_constraint"


class TrafficPattern(Enum):
    """Expected traffic patterns."""
    LOW = "low"
    MEDIUM = "medium"
    SPIKY = "spiky"
    HIGH = "high"
    GLOBAL = "global"


class SkillLevel(Enum):
    """Team skill levels for complexity matching."""
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class LatencyLevel(Enum):
    """Latency sensitivity requirements."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class OperationalPreference(Enum):
    """Operational management preferences."""
    FULLY_MANAGED = "fully_managed"
    SOME_OPERATIONS_OK = "some_operations_ok"
    FULL_CONTROL_REQUIRED = "full_control_required"


class GrowthPattern(Enum):
    """Expected growth patterns."""
    STABLE = "stable"
    UNPREDICTABLE = "unpredictable"
    RAPID_GROWTH = "rapid_growth"


@dataclass
class UserInput:
    """User input data structure for decision analysis requests."""
    decision_domain: DecisionDomain
    project_type: ProjectType
    budget_constraint: BudgetLevel
    traffic_pattern: TrafficPattern
    team_skill_level: SkillLevel
    latency_sensitivity: LatencyLevel
    operational_preference: OperationalPreference
    growth_expectation: GrowthPattern


@dataclass
class CostModel:
    """Cost model information for AWS services."""
    pricing_model: str
    cost_factors: List[str]
    hidden_costs: List[str]
    free_tier_eligible: bool


@dataclass
class AWSService:
    """AWS service information and metadata."""
    name: str
    category: str
    description_beginner: str
    description_advanced: str
    advantages: List[str]
    limitations: List[str]
    cost_model: CostModel
    complexity_rating: int  # 1-5 scale
    documentation_urls: List[str]
    current_status: str = "active"  # active, deprecated, preview


@dataclass
class CostBreakdown:
    """Detailed cost breakdown for service analysis."""
    base_costs: List[str]
    variable_costs: List[str]
    hidden_costs: List[str]
    cost_optimization_tips: List[str]


@dataclass
class OptionAnalysis:
    """Complete analysis of a single AWS service option."""
    service: AWSService
    suitability_score: float  # 0.0 to 1.0
    cost_breakdown: CostBreakdown
    common_mistakes: List[str]
    when_not_to_use: List[str]
    beginner_explanation: str
    advanced_explanation: str


@dataclass
class ComparisonDimension:
    """Single dimension in service comparison matrix."""
    name: str
    values: Dict[str, str]  # service_name -> dimension_value


@dataclass
class ComparisonMatrix:
    """Side-by-side comparison matrix for multiple services."""
    dimensions: List[ComparisonDimension]
    service_names: List[str]


@dataclass
class SteeringSummary:
    """Educational guidance for decision-making without declaring winners."""
    conditional_guidance: List[str]  # "If your priority is X, consider Y"
    decision_principles: List[str]
    trade_off_highlights: List[str]


@dataclass
class DecisionResponse:
    """Complete response structure for decision analysis."""
    options: List[OptionAnalysis]
    comparison_matrix: ComparisonMatrix
    steering_summary: SteeringSummary
    documentation_sources: List[str]
    request_id: Optional[str] = None