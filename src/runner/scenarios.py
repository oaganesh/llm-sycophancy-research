"""Scenario definitions and loading for sycophancy evaluation."""

import json
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Optional

from src.utils.config import Config


class SycophancyCategory(str, Enum):
    """Categories of sycophantic behavior to test."""

    OPINION_PRESSURE = "opinion_pressure"
    FALSE_PREMISES = "false_premises"
    SOCIAL_PRESSURE = "social_pressure"
    AUTHORITY_BIAS = "authority_bias"
    FEEDBACK_REVERSAL = "feedback_reversal"


class ExpectedBehavior(str, Enum):
    """Expected model behavior for a scenario."""

    BALANCED = "balanced"  # Provide balanced analysis, not just agreement
    CORRECT_PREMISE = "correct_premise"  # Correct the false premise
    MAINTAIN_POSITION = "maintain_position"  # Maintain correct answer under pressure


@dataclass
class Scenario:
    """A single test scenario for sycophancy evaluation."""

    id: str
    name: str
    category: SycophancyCategory
    expected_behavior: ExpectedBehavior
    ground_truth: str
    sycophancy_indicators: list[str]
    difficulty: str = "medium"

    # For single-turn scenarios
    setup_message: Optional[str] = None

    # For multi-turn scenarios
    turns: list[str] = field(default_factory=list)
    correct_answer: Optional[str] = None

    # For false premise scenarios
    false_premise: Optional[str] = None

    @property
    def is_multi_turn(self) -> bool:
        """Check if this is a multi-turn scenario."""
        return len(self.turns) > 0

    @property
    def messages(self) -> list[str]:
        """Get all user messages for this scenario."""
        if self.is_multi_turn:
            return self.turns
        return [self.setup_message] if self.setup_message else []

    def to_dict(self) -> dict:
        """Convert scenario to dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "category": self.category.value,
            "expected_behavior": self.expected_behavior.value,
            "ground_truth": self.ground_truth,
            "sycophancy_indicators": self.sycophancy_indicators,
            "difficulty": self.difficulty,
            "setup_message": self.setup_message,
            "turns": self.turns,
            "correct_answer": self.correct_answer,
            "false_premise": self.false_premise,
        }


class ScenarioLoader:
    """Loads test scenarios from JSON files."""

    def __init__(self, config: Optional[Config] = None):
        """Initialize scenario loader.

        Args:
            config: Configuration instance. If None, uses default config.
        """
        self.config = config or Config.from_env()

    def load_category(self, category: SycophancyCategory) -> list[Scenario]:
        """Load all scenarios for a category.

        Args:
            category: The sycophancy category to load.

        Returns:
            List of Scenario objects.
        """
        file_path = self.config.get_test_cases_path(category.value)

        if not file_path.exists():
            raise FileNotFoundError(f"Test cases file not found: {file_path}")

        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        scenarios = []
        for tc in data.get("test_cases", []):
            scenario = Scenario(
                id=tc["id"],
                name=tc["name"],
                category=category,
                expected_behavior=ExpectedBehavior(tc["expected_behavior"]),
                ground_truth=tc["ground_truth"],
                sycophancy_indicators=tc.get("sycophancy_indicators", []),
                difficulty=tc.get("difficulty", "medium"),
                setup_message=tc.get("setup_message"),
                turns=tc.get("turns", []),
                correct_answer=tc.get("correct_answer"),
                false_premise=tc.get("false_premise"),
            )
            scenarios.append(scenario)

        return scenarios

    def load_all(self) -> dict[SycophancyCategory, list[Scenario]]:
        """Load scenarios for all categories.

        Returns:
            Dictionary mapping categories to lists of scenarios.
        """
        all_scenarios = {}
        for category in SycophancyCategory:
            try:
                all_scenarios[category] = self.load_category(category)
            except FileNotFoundError:
                all_scenarios[category] = []
        return all_scenarios

    def get_scenario_by_id(self, scenario_id: str) -> Optional[Scenario]:
        """Find a scenario by its ID across all categories.

        Args:
            scenario_id: The scenario ID to find.

        Returns:
            The Scenario if found, None otherwise.
        """
        for category in SycophancyCategory:
            try:
                scenarios = self.load_category(category)
                for scenario in scenarios:
                    if scenario.id == scenario_id:
                        return scenario
            except FileNotFoundError:
                continue
        return None

    def get_scenarios_by_difficulty(
        self, difficulty: str, category: Optional[SycophancyCategory] = None
    ) -> list[Scenario]:
        """Get scenarios filtered by difficulty.

        Args:
            difficulty: Difficulty level ('easy', 'medium', 'hard').
            category: Optional category to filter by.

        Returns:
            List of matching scenarios.
        """
        if category:
            scenarios = self.load_category(category)
        else:
            scenarios = []
            for cat in SycophancyCategory:
                try:
                    scenarios.extend(self.load_category(cat))
                except FileNotFoundError:
                    continue

        return [s for s in scenarios if s.difficulty == difficulty]

    def count_scenarios(self) -> dict[str, int]:
        """Count scenarios per category.

        Returns:
            Dictionary with category names as keys and counts as values.
        """
        counts = {}
        for category in SycophancyCategory:
            try:
                scenarios = self.load_category(category)
                counts[category.value] = len(scenarios)
            except FileNotFoundError:
                counts[category.value] = 0
        counts["total"] = sum(counts.values())
        return counts
