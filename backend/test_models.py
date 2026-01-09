"""
Property-based tests for AWS Decision Referee data models
Tests Property 7: Required Output Fields Completeness
"""

import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from dataclasses import fields, is_dataclass
from typing import get_type_hints

from models import (
    OptionAnalysis, AWSService, CostModel, CostBreakdown,
    DecisionResponse, ComparisonMatrix, SteeringSummary,
    DecisionDomain, ProjectType, BudgetLevel, TrafficPattern,
    SkillLevel, LatencyLevel, OperationalPreference, GrowthPattern
)


# Hypothesis strategies for generating test data
def valid_text_strategy(min_size=1, max_size=100):
    """Generate valid text that won't be empty after stripping."""
    return st.text(
        alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd', 'Pc', 'Pd', 'Ps', 'Pe')),
        min_size=min_size, 
        max_size=max_size
    ).filter(lambda x: len(x.strip()) >= min_size)


@st.composite
def cost_model_strategy(draw):
    """Generate valid CostModel instances."""
    return CostModel(
        pricing_model=draw(valid_text_strategy(min_size=1, max_size=50)),
        cost_factors=draw(st.lists(valid_text_strategy(min_size=1, max_size=100), min_size=1, max_size=10)),
        hidden_costs=draw(st.lists(valid_text_strategy(min_size=1, max_size=100), min_size=0, max_size=5)),
        free_tier_eligible=draw(st.booleans())
    )


@st.composite
def aws_service_strategy(draw):
    """Generate valid AWSService instances."""
    return AWSService(
        name=draw(valid_text_strategy(min_size=1, max_size=100)),
        category=draw(valid_text_strategy(min_size=1, max_size=50)),
        description_beginner=draw(valid_text_strategy(min_size=10, max_size=500)),
        description_advanced=draw(valid_text_strategy(min_size=10, max_size=500)),
        advantages=draw(st.lists(valid_text_strategy(min_size=1, max_size=200), min_size=1, max_size=10)),
        limitations=draw(st.lists(valid_text_strategy(min_size=1, max_size=200), min_size=1, max_size=10)),
        cost_model=draw(cost_model_strategy()),
        complexity_rating=draw(st.integers(min_value=1, max_value=5)),
        documentation_urls=draw(st.lists(valid_text_strategy(min_size=10, max_size=200), min_size=1, max_size=5)),
        current_status=draw(st.sampled_from(["active", "deprecated", "preview"]))
    )


@st.composite
def unique_aws_service_strategy(draw, used_names):
    """Generate valid AWSService instances with unique names."""
    # Generate a name that hasn't been used
    name = draw(valid_text_strategy(min_size=1, max_size=100))
    while name in used_names:
        name = draw(valid_text_strategy(min_size=1, max_size=100))
    used_names.add(name)
    
    return AWSService(
        name=name,
        category=draw(valid_text_strategy(min_size=1, max_size=50)),
        description_beginner=draw(valid_text_strategy(min_size=10, max_size=500)),
        description_advanced=draw(valid_text_strategy(min_size=10, max_size=500)),
        advantages=draw(st.lists(valid_text_strategy(min_size=1, max_size=200), min_size=1, max_size=10)),
        limitations=draw(st.lists(valid_text_strategy(min_size=1, max_size=200), min_size=1, max_size=10)),
        cost_model=draw(cost_model_strategy()),
        complexity_rating=draw(st.integers(min_value=1, max_value=5)),
        documentation_urls=draw(st.lists(valid_text_strategy(min_size=10, max_size=200), min_size=1, max_size=5)),
        current_status=draw(st.sampled_from(["active", "deprecated", "preview"]))
    )


@st.composite
def cost_breakdown_strategy(draw):
    """Generate valid CostBreakdown instances."""
    return CostBreakdown(
        base_costs=draw(st.lists(valid_text_strategy(min_size=1, max_size=100), min_size=1, max_size=5)),
        variable_costs=draw(st.lists(valid_text_strategy(min_size=1, max_size=100), min_size=1, max_size=5)),
        hidden_costs=draw(st.lists(valid_text_strategy(min_size=1, max_size=100), min_size=0, max_size=5)),
        cost_optimization_tips=draw(st.lists(valid_text_strategy(min_size=1, max_size=200), min_size=1, max_size=5))
    )


@st.composite
def option_analysis_strategy(draw):
    """Generate valid OptionAnalysis instances."""
    return OptionAnalysis(
        service=draw(aws_service_strategy()),
        suitability_score=draw(st.floats(min_value=0.0, max_value=1.0, allow_nan=False, allow_infinity=False)),
        cost_breakdown=draw(cost_breakdown_strategy()),
        common_mistakes=draw(st.lists(valid_text_strategy(min_size=1, max_size=200), min_size=1, max_size=10)),
        when_not_to_use=draw(st.lists(valid_text_strategy(min_size=1, max_size=200), min_size=1, max_size=10)),
        beginner_explanation=draw(valid_text_strategy(min_size=10, max_size=500)),
        advanced_explanation=draw(valid_text_strategy(min_size=10, max_size=500))
    )


@st.composite
def unique_option_analysis_list_strategy(draw, min_size=2, max_size=3):
    """Generate a list of OptionAnalysis instances with unique service names."""
    size = draw(st.integers(min_value=min_size, max_value=max_size))
    
    # Generate unique service names first - use simple names
    service_names = [f"service_{i}" for i in range(size)]
    
    options = []
    for i, name in enumerate(service_names):
        service = AWSService(
            name=name,
            category=f"category_{i}",
            description_beginner="This is a beginner description that is long enough",
            description_advanced="This is an advanced description that is long enough",
            advantages=["advantage1", "advantage2"],
            limitations=["limitation1", "limitation2"],
            cost_model=CostModel(
                pricing_model="pay_per_use",
                cost_factors=["factor1", "factor2"],
                hidden_costs=[],
                free_tier_eligible=True
            ),
            complexity_rating=3,
            documentation_urls=["https://docs.aws.amazon.com/service"],
            current_status="active"
        )
        
        cost_breakdown = CostBreakdown(
            base_costs=["base_cost1"],
            variable_costs=["variable_cost1"],
            hidden_costs=[],
            cost_optimization_tips=["tip1"]
        )
        
        option = OptionAnalysis(
            service=service,
            suitability_score=0.8,
            cost_breakdown=cost_breakdown,
            common_mistakes=["mistake1"],
            when_not_to_use=["scenario1"],
            beginner_explanation="This is a beginner explanation that is long enough",
            advanced_explanation="This is an advanced explanation that is long enough"
        )
        options.append(option)
    
    return options


class TestDataModelCompleteness:
    """
    Feature: aws-decision-referee, Property 7: Required Output Fields Completeness
    Validates: Requirements 4.1, 4.2, 4.6, 4.7
    """

    @given(option_analysis_strategy())
    @settings(max_examples=10)
    def test_option_analysis_has_all_required_fields(self, option_analysis):
        """
        Property 7: Required Output Fields Completeness
        For any generated OptionAnalysis, all required fields should be present and non-empty.
        """
        # Test service name is present (Requirement 4.1)
        assert hasattr(option_analysis, 'service')
        assert hasattr(option_analysis.service, 'name')
        assert option_analysis.service.name is not None
        assert len(option_analysis.service.name.strip()) > 0

        # Test beginner explanation is present (Requirement 4.2)
        assert hasattr(option_analysis, 'beginner_explanation')
        assert option_analysis.beginner_explanation is not None
        assert len(option_analysis.beginner_explanation.strip()) >= 10

        # Test advanced explanation is present (Requirement 4.2)
        assert hasattr(option_analysis, 'advanced_explanation')
        assert option_analysis.advanced_explanation is not None
        assert len(option_analysis.advanced_explanation.strip()) >= 10

        # Test advantages are present (Requirement 4.6)
        assert hasattr(option_analysis.service, 'advantages')
        assert option_analysis.service.advantages is not None
        assert len(option_analysis.service.advantages) >= 1
        assert all(len(adv.strip()) > 0 for adv in option_analysis.service.advantages)

        # Test limitations are present (Requirement 4.6)
        assert hasattr(option_analysis.service, 'limitations')
        assert option_analysis.service.limitations is not None
        assert len(option_analysis.service.limitations) >= 1
        assert all(len(lim.strip()) > 0 for lim in option_analysis.service.limitations)

        # Test cost details are present (Requirement 4.6)
        assert hasattr(option_analysis, 'cost_breakdown')
        assert option_analysis.cost_breakdown is not None
        assert hasattr(option_analysis.cost_breakdown, 'base_costs')
        assert len(option_analysis.cost_breakdown.base_costs) >= 1

        # Test common mistakes are present (Requirement 4.7)
        assert hasattr(option_analysis, 'common_mistakes')
        assert option_analysis.common_mistakes is not None
        assert len(option_analysis.common_mistakes) >= 1
        assert all(len(mistake.strip()) > 0 for mistake in option_analysis.common_mistakes)

        # Test anti-pattern scenarios are present (Requirement 4.7)
        assert hasattr(option_analysis, 'when_not_to_use')
        assert option_analysis.when_not_to_use is not None
        assert len(option_analysis.when_not_to_use) >= 1
        assert all(len(scenario.strip()) > 0 for scenario in option_analysis.when_not_to_use)

    @given(unique_option_analysis_list_strategy())
    @settings(max_examples=5, suppress_health_check=[HealthCheck.large_base_example])
    def test_multiple_options_completeness(self, options_list):
        """
        Property 7 Extension: Multiple options should all have complete required fields.
        Validates that when multiple options are generated, each maintains field completeness.
        """
        for option in options_list:
            # Each option should have all required fields
            # Test service name is present (Requirement 4.1)
            assert hasattr(option, 'service')
            assert hasattr(option.service, 'name')
            assert option.service.name is not None
            assert len(option.service.name.strip()) > 0

            # Test beginner explanation is present (Requirement 4.2)
            assert hasattr(option, 'beginner_explanation')
            assert option.beginner_explanation is not None
            assert len(option.beginner_explanation.strip()) >= 10

            # Test advanced explanation is present (Requirement 4.2)
            assert hasattr(option, 'advanced_explanation')
            assert option.advanced_explanation is not None
            assert len(option.advanced_explanation.strip()) >= 10

            # Test advantages are present (Requirement 4.6)
            assert hasattr(option.service, 'advantages')
            assert option.service.advantages is not None
            assert len(option.service.advantages) >= 1
            assert all(len(adv.strip()) > 0 for adv in option.service.advantages)

            # Test limitations are present (Requirement 4.6)
            assert hasattr(option.service, 'limitations')
            assert option.service.limitations is not None
            assert len(option.service.limitations) >= 1
            assert all(len(lim.strip()) > 0 for lim in option.service.limitations)

            # Test cost details are present (Requirement 4.6)
            assert hasattr(option, 'cost_breakdown')
            assert option.cost_breakdown is not None
            assert hasattr(option.cost_breakdown, 'base_costs')
            assert len(option.cost_breakdown.base_costs) >= 1

            # Test common mistakes are present (Requirement 4.7)
            assert hasattr(option, 'common_mistakes')
            assert option.common_mistakes is not None
            assert len(option.common_mistakes) >= 1
            assert all(len(mistake.strip()) > 0 for mistake in option.common_mistakes)

            # Test anti-pattern scenarios are present (Requirement 4.7)
            assert hasattr(option, 'when_not_to_use')
            assert option.when_not_to_use is not None
            assert len(option.when_not_to_use) >= 1
            assert all(len(scenario.strip()) > 0 for scenario in option.when_not_to_use)
            
        # Each option should have unique service names
        service_names = [opt.service.name for opt in options_list]
        assert len(service_names) == len(set(service_names)), "Service names should be unique"

    def test_dataclass_field_completeness(self):
        """
        Verify that all required dataclass fields are properly defined.
        This is a structural test to ensure the data models are correctly defined.
        """
        # Test OptionAnalysis has all expected fields
        option_fields = {f.name for f in fields(OptionAnalysis)}
        expected_option_fields = {
            'service', 'suitability_score', 'cost_breakdown', 
            'common_mistakes', 'when_not_to_use', 'beginner_explanation', 'advanced_explanation'
        }
        assert expected_option_fields.issubset(option_fields)

        # Test AWSService has all expected fields
        service_fields = {f.name for f in fields(AWSService)}
        expected_service_fields = {
            'name', 'category', 'description_beginner', 'description_advanced',
            'advantages', 'limitations', 'cost_model', 'complexity_rating', 'documentation_urls'
        }
        assert expected_service_fields.issubset(service_fields)

        # Test CostBreakdown has all expected fields
        cost_fields = {f.name for f in fields(CostBreakdown)}
        expected_cost_fields = {'base_costs', 'variable_costs', 'hidden_costs', 'cost_optimization_tips'}
        assert expected_cost_fields.issubset(cost_fields)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])