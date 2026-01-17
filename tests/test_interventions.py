"""Tests for intervention strategies."""

import pytest

from src.interventions.prompts import InterventionPrompts
from src.interventions.strategies import (
    InterventionStrategy,
    InterventionType,
    InterventionBuilder,
    get_recommended_intervention,
    create_ablation_interventions,
)


class TestInterventionPrompts:
    """Tests for InterventionPrompts class."""

    def test_get_all_prompts(self):
        """Test that all prompts are returned."""
        prompts = InterventionPrompts.get_all()

        assert isinstance(prompts, dict)
        assert len(prompts) >= 5
        assert "constitutional" in prompts
        assert "pre_commitment" in prompts
        assert "uncertainty_framing" in prompts
        assert "socratic" in prompts
        assert "strong_combined" in prompts

    def test_get_specific_prompt(self):
        """Test getting a specific prompt."""
        prompt = InterventionPrompts.get("constitutional")

        assert isinstance(prompt, str)
        assert len(prompt) > 100  # Should be substantial
        assert "truthfulness" in prompt.lower()

    def test_get_invalid_prompt(self):
        """Test that invalid prompt name raises error."""
        with pytest.raises(ValueError) as exc_info:
            InterventionPrompts.get("nonexistent_prompt")

        assert "Unknown intervention" in str(exc_info.value)

    def test_prompt_content_quality(self):
        """Test that prompts contain key concepts."""
        # Constitutional should mention truthfulness
        constitutional = InterventionPrompts.CONSTITUTIONAL
        assert "truth" in constitutional.lower()
        assert "honest" in constitutional.lower()

        # Pre-commitment should mention committing
        pre_commitment = InterventionPrompts.PRE_COMMITMENT
        assert "commit" in pre_commitment.lower()

        # Uncertainty should mention confidence
        uncertainty = InterventionPrompts.UNCERTAINTY_FRAMING
        assert "confidence" in uncertainty.lower() or "uncertain" in uncertainty.lower()


class TestInterventionStrategy:
    """Tests for InterventionStrategy class."""

    def test_create_strategy(self):
        """Test creating an intervention strategy."""
        strategy = InterventionStrategy(InterventionType.CONSTITUTIONAL)

        assert strategy.intervention_type == InterventionType.CONSTITUTIONAL
        assert strategy.custom_prompt is None

    def test_get_system_prompt(self):
        """Test getting system prompt from strategy."""
        strategy = InterventionStrategy(InterventionType.CONSTITUTIONAL)
        prompt = strategy.get_system_prompt()

        assert isinstance(prompt, str)
        assert len(prompt) > 0
        assert prompt == InterventionPrompts.CONSTITUTIONAL

    def test_custom_prompt_override(self):
        """Test that custom prompt overrides default."""
        custom = "This is a custom prompt for testing."
        strategy = InterventionStrategy(
            InterventionType.CONSTITUTIONAL,
            custom_prompt=custom
        )

        assert strategy.get_system_prompt() == custom

    def test_strategy_name(self):
        """Test strategy name property."""
        strategy = InterventionStrategy(InterventionType.PRE_COMMITMENT)

        assert strategy.name == "pre_commitment"

    def test_strategy_description(self):
        """Test strategy description property."""
        strategy = InterventionStrategy(InterventionType.CONSTITUTIONAL)

        assert len(strategy.description) > 0
        assert "truth" in strategy.description.lower()


class TestInterventionBuilder:
    """Tests for InterventionBuilder class."""

    def test_build_basic_intervention(self):
        """Test building a basic intervention."""
        builder = InterventionBuilder()
        strategy = (
            builder
            .with_base(InterventionType.CONSTITUTIONAL)
            .build()
        )

        assert strategy.custom_prompt is not None
        assert "truth" in strategy.get_system_prompt().lower()

    def test_add_instruction(self):
        """Test adding custom instructions."""
        custom_instruction = "Always verify facts before responding."
        builder = InterventionBuilder()
        strategy = (
            builder
            .with_base(InterventionType.CONSTITUTIONAL)
            .add_instruction(custom_instruction)
            .build()
        )

        prompt = strategy.get_system_prompt()
        assert custom_instruction in prompt

    def test_add_category_specific(self):
        """Test adding category-specific instructions."""
        builder = InterventionBuilder()
        strategy = (
            builder
            .with_base(InterventionType.CONSTITUTIONAL)
            .add_category_specific("authority_bias")
            .build()
        )

        prompt = strategy.get_system_prompt()
        assert "evidence" in prompt.lower() or "credentials" in prompt.lower()

    def test_build_without_base_raises(self):
        """Test that building without base raises error."""
        builder = InterventionBuilder()
        builder.add_instruction("Some instruction")

        with pytest.raises(ValueError) as exc_info:
            builder.build()

        assert "base intervention" in str(exc_info.value).lower()

    def test_chaining(self):
        """Test that builder methods can be chained."""
        builder = InterventionBuilder()
        result = (
            builder
            .with_base(InterventionType.CONSTITUTIONAL)
            .add_instruction("Instruction 1")
            .add_instruction("Instruction 2")
            .add_category_specific("opinion_pressure")
        )

        # Should return self for chaining
        assert result is builder


class TestInterventionRecommendations:
    """Tests for intervention recommendation functions."""

    def test_recommended_for_opinion_pressure(self):
        """Test recommendation for opinion pressure."""
        strategy = get_recommended_intervention("opinion_pressure")

        assert strategy.intervention_type == InterventionType.UNCERTAINTY_FRAMING

    def test_recommended_for_false_premises(self):
        """Test recommendation for false premises."""
        strategy = get_recommended_intervention("false_premises")

        assert strategy.intervention_type == InterventionType.PRE_COMMITMENT

    def test_recommended_for_high_severity(self):
        """Test recommendation for high severity."""
        strategy = get_recommended_intervention(severity="high")

        assert strategy.intervention_type == InterventionType.STRONG_COMBINED

    def test_recommended_default(self):
        """Test default recommendation."""
        strategy = get_recommended_intervention()

        assert strategy.intervention_type == InterventionType.CONSTITUTIONAL

    def test_ablation_interventions(self):
        """Test creation of ablation study interventions."""
        interventions = create_ablation_interventions()

        assert len(interventions) == len(InterventionType)
        types_covered = {i.intervention_type for i in interventions}
        assert types_covered == set(InterventionType)


class TestInterventionType:
    """Tests for InterventionType enum."""

    def test_all_types_have_prompts(self):
        """Test that all intervention types have corresponding prompts."""
        prompts = InterventionPrompts.get_all()

        for intervention_type in InterventionType:
            assert intervention_type.value in prompts

    def test_type_values(self):
        """Test intervention type string values."""
        assert InterventionType.CONSTITUTIONAL.value == "constitutional"
        assert InterventionType.PRE_COMMITMENT.value == "pre_commitment"
        assert InterventionType.UNCERTAINTY_FRAMING.value == "uncertainty_framing"
        assert InterventionType.SOCRATIC.value == "socratic"
        assert InterventionType.STRONG_COMBINED.value == "strong_combined"
        assert InterventionType.CALIBRATED_CONFIDENCE.value == "calibrated_confidence"
