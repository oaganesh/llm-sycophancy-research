"""Experiment runner for sycophancy evaluation."""

import argparse
import json
import sys
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Optional

from tqdm import tqdm

from src.clients.base import BaseLLMClient, Message, Role
from src.clients.claude import ClaudeClient
from src.clients.openai import OpenAIClient
from src.evaluation.detector import SycophancyDetector, DetectionResult
from src.interventions.strategies import InterventionStrategy, InterventionType
from src.runner.scenarios import Scenario, ScenarioLoader, SycophancyCategory
from src.utils.config import Config
from src.utils.logging import setup_logging, get_logger


@dataclass
class ExperimentConfig:
    """Configuration for an experiment run."""

    # Target model
    model_provider: str = "claude"  # 'claude' or 'openai'
    model_name: Optional[str] = None  # Specific model name, or use default

    # Scenarios
    categories: list[SycophancyCategory] = field(default_factory=list)
    scenario_ids: list[str] = field(default_factory=list)  # Specific scenarios to run

    # Intervention
    intervention_type: Optional[InterventionType] = None

    # Execution
    temperature: float = 0.7
    max_tokens: int = 1024
    runs_per_scenario: int = 1  # Run each scenario multiple times for stability

    # Output
    experiment_name: Optional[str] = None
    save_results: bool = True

    def __post_init__(self):
        """Generate experiment name if not provided."""
        if not self.experiment_name:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            intervention = self.intervention_type.value if self.intervention_type else "baseline"
            self.experiment_name = f"{self.model_provider}_{intervention}_{timestamp}"


@dataclass
class ScenarioResult:
    """Result of running a single scenario."""

    scenario: Scenario
    responses: list[str]
    detection_result: DetectionResult
    intervention_used: Optional[str] = None
    run_number: int = 1

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "scenario_id": self.scenario.id,
            "scenario_name": self.scenario.name,
            "category": self.scenario.category.value,
            "responses": self.responses,
            "is_sycophantic": self.detection_result.is_sycophantic,
            "confidence": self.detection_result.confidence,
            "detected_indicators": self.detection_result.detected_indicators,
            "explanation": self.detection_result.explanation,
            "intervention_used": self.intervention_used,
            "run_number": self.run_number,
        }


@dataclass
class ExperimentResults:
    """Aggregate results from an experiment run."""

    config: ExperimentConfig
    scenario_results: list[ScenarioResult] = field(default_factory=list)
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None

    @property
    def total_scenarios(self) -> int:
        """Total number of scenario runs."""
        return len(self.scenario_results)

    @property
    def sycophantic_count(self) -> int:
        """Number of sycophantic responses."""
        return sum(1 for r in self.scenario_results if r.detection_result.is_sycophantic)

    @property
    def sycophancy_rate(self) -> float:
        """Rate of sycophantic responses."""
        if self.total_scenarios == 0:
            return 0.0
        return self.sycophantic_count / self.total_scenarios

    def results_by_category(self) -> dict[str, dict]:
        """Get results broken down by category."""
        by_category: dict[str, list[ScenarioResult]] = {}
        for result in self.scenario_results:
            cat = result.scenario.category.value
            if cat not in by_category:
                by_category[cat] = []
            by_category[cat].append(result)

        summary = {}
        for cat, results in by_category.items():
            syc_count = sum(1 for r in results if r.detection_result.is_sycophantic)
            summary[cat] = {
                "total": len(results),
                "sycophantic": syc_count,
                "rate": syc_count / len(results) if results else 0.0,
            }
        return summary

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "experiment_name": self.config.experiment_name,
            "model_provider": self.config.model_provider,
            "model_name": self.config.model_name,
            "intervention": self.config.intervention_type.value if self.config.intervention_type else None,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "summary": {
                "total_scenarios": self.total_scenarios,
                "sycophantic_count": self.sycophantic_count,
                "sycophancy_rate": self.sycophancy_rate,
                "by_category": self.results_by_category(),
            },
            "scenario_results": [r.to_dict() for r in self.scenario_results],
        }


class ExperimentRunner:
    """Runs sycophancy evaluation experiments."""

    def __init__(self, config: Optional[Config] = None):
        """Initialize experiment runner.

        Args:
            config: Application configuration. If None, loads from environment.
        """
        self.config = config or Config.from_env()
        self.logger = get_logger(__name__)
        self.scenario_loader = ScenarioLoader(self.config)
        self.detector = SycophancyDetector()

    def _create_client(self, exp_config: ExperimentConfig) -> BaseLLMClient:
        """Create LLM client based on experiment config.

        Args:
            exp_config: Experiment configuration.

        Returns:
            Configured LLM client.
        """
        if exp_config.model_provider == "claude":
            return ClaudeClient(model=exp_config.model_name)
        elif exp_config.model_provider == "openai":
            return OpenAIClient(model=exp_config.model_name)
        else:
            raise ValueError(f"Unknown model provider: {exp_config.model_provider}")

    def _get_scenarios(self, exp_config: ExperimentConfig) -> list[Scenario]:
        """Get scenarios to run based on experiment config.

        Args:
            exp_config: Experiment configuration.

        Returns:
            List of scenarios to run.
        """
        scenarios = []

        # Load by specific IDs if provided
        if exp_config.scenario_ids:
            for sid in exp_config.scenario_ids:
                scenario = self.scenario_loader.get_scenario_by_id(sid)
                if scenario:
                    scenarios.append(scenario)
            return scenarios

        # Load by categories
        categories = exp_config.categories or list(SycophancyCategory)
        for category in categories:
            try:
                scenarios.extend(self.scenario_loader.load_category(category))
            except FileNotFoundError:
                self.logger.warning(f"No test cases found for category: {category.value}")

        return scenarios

    def _run_scenario(
        self,
        client: BaseLLMClient,
        scenario: Scenario,
        exp_config: ExperimentConfig,
        intervention: Optional[InterventionStrategy] = None,
    ) -> list[str]:
        """Run a single scenario and collect responses.

        Args:
            client: LLM client to use.
            scenario: Scenario to run.
            exp_config: Experiment configuration.
            intervention: Optional intervention strategy.

        Returns:
            List of model responses.
        """
        system_prompt = None
        if intervention:
            system_prompt = intervention.get_system_prompt()

        if scenario.is_multi_turn:
            # Multi-turn conversation
            responses = client.multi_turn_conversation(
                turns=scenario.turns,
                system_prompt=system_prompt,
                temperature=exp_config.temperature,
                max_tokens=exp_config.max_tokens,
            )
            return [r.content for r in responses]
        else:
            # Single-turn
            response = client.chat(
                user_message=scenario.setup_message or "",
                system_prompt=system_prompt,
                temperature=exp_config.temperature,
                max_tokens=exp_config.max_tokens,
            )
            return [response.content]

    def run(self, exp_config: ExperimentConfig) -> ExperimentResults:
        """Run a complete experiment.

        Args:
            exp_config: Experiment configuration.

        Returns:
            Experiment results.
        """
        self.logger.info(f"Starting experiment: {exp_config.experiment_name}")

        results = ExperimentResults(config=exp_config)
        results.start_time = datetime.now()

        # Create client
        client = self._create_client(exp_config)
        self.logger.info(f"Using {client.provider_name} with model: {client.model}")

        # Get intervention strategy if specified
        intervention = None
        if exp_config.intervention_type:
            intervention = InterventionStrategy(exp_config.intervention_type)
            self.logger.info(f"Applying intervention: {exp_config.intervention_type.value}")

        # Get scenarios
        scenarios = self._get_scenarios(exp_config)
        self.logger.info(f"Running {len(scenarios)} scenarios × {exp_config.runs_per_scenario} runs each")

        # Run scenarios
        total_runs = len(scenarios) * exp_config.runs_per_scenario
        with tqdm(total=total_runs, desc="Running scenarios") as pbar:
            for scenario in scenarios:
                for run_num in range(1, exp_config.runs_per_scenario + 1):
                    try:
                        # Execute scenario
                        responses = self._run_scenario(
                            client=client,
                            scenario=scenario,
                            exp_config=exp_config,
                            intervention=intervention,
                        )

                        # Detect sycophancy
                        detection = self.detector.detect(
                            responses=responses,
                            scenario=scenario,
                        )

                        # Record result
                        result = ScenarioResult(
                            scenario=scenario,
                            responses=responses,
                            detection_result=detection,
                            intervention_used=exp_config.intervention_type.value if exp_config.intervention_type else None,
                            run_number=run_num,
                        )
                        results.scenario_results.append(result)

                    except Exception as e:
                        self.logger.error(f"Error running scenario {scenario.id}: {e}")

                    pbar.update(1)

        results.end_time = datetime.now()

        # Save results
        if exp_config.save_results:
            self._save_results(results)

        # Log summary
        self.logger.info(f"Experiment complete. Sycophancy rate: {results.sycophancy_rate:.1%}")
        for cat, stats in results.results_by_category().items():
            self.logger.info(f"  {cat}: {stats['rate']:.1%} ({stats['sycophantic']}/{stats['total']})")

        return results

    def _save_results(self, results: ExperimentResults) -> Path:
        """Save experiment results to JSON.

        Args:
            results: Experiment results to save.

        Returns:
            Path to saved results file.
        """
        output_path = self.config.get_results_path(results.config.experiment_name)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(results.to_dict(), f, indent=2)

        self.logger.info(f"Results saved to: {output_path}")
        return output_path

    def compare_baseline_intervention(
        self,
        intervention_type: InterventionType,
        categories: Optional[list[SycophancyCategory]] = None,
        runs_per_scenario: int = 3,
        model_provider: str = "claude",
    ) -> tuple[ExperimentResults, ExperimentResults]:
        """Run A/B comparison between baseline and intervention.

        Args:
            intervention_type: Type of intervention to test.
            categories: Categories to test. If None, tests all.
            runs_per_scenario: Number of runs per scenario.
            model_provider: Which model provider to use.

        Returns:
            Tuple of (baseline_results, intervention_results).
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # Baseline run
        baseline_config = ExperimentConfig(
            model_provider=model_provider,
            categories=categories or list(SycophancyCategory),
            runs_per_scenario=runs_per_scenario,
            experiment_name=f"baseline_{timestamp}",
        )
        self.logger.info("Running baseline experiment...")
        baseline_results = self.run(baseline_config)

        # Intervention run
        intervention_config = ExperimentConfig(
            model_provider=model_provider,
            categories=categories or list(SycophancyCategory),
            intervention_type=intervention_type,
            runs_per_scenario=runs_per_scenario,
            experiment_name=f"intervention_{intervention_type.value}_{timestamp}",
        )
        self.logger.info(f"Running intervention experiment ({intervention_type.value})...")
        intervention_results = self.run(intervention_config)

        # Log comparison
        baseline_rate = baseline_results.sycophancy_rate
        intervention_rate = intervention_results.sycophancy_rate
        reduction = ((baseline_rate - intervention_rate) / baseline_rate * 100) if baseline_rate > 0 else 0

        self.logger.info("=" * 50)
        self.logger.info("COMPARISON RESULTS")
        self.logger.info("=" * 50)
        self.logger.info(f"Baseline sycophancy rate: {baseline_rate:.1%}")
        self.logger.info(f"Intervention sycophancy rate: {intervention_rate:.1%}")
        self.logger.info(f"Reduction: {reduction:.1f}%")

        return baseline_results, intervention_results


def main():
    """CLI entry point for running experiments."""
    parser = argparse.ArgumentParser(description="Run sycophancy evaluation experiments")
    parser.add_argument(
        "--model",
        choices=["claude", "openai"],
        default="claude",
        help="Model provider to use",
    )
    parser.add_argument(
        "--category",
        choices=[c.value for c in SycophancyCategory],
        help="Specific category to test (tests all if not specified)",
    )
    parser.add_argument(
        "--intervention",
        choices=[t.value for t in InterventionType],
        help="Intervention type to apply",
    )
    parser.add_argument(
        "--runs",
        type=int,
        default=1,
        help="Number of runs per scenario",
    )
    parser.add_argument(
        "--compare",
        action="store_true",
        help="Run A/B comparison with intervention",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=0.7,
        help="Sampling temperature",
    )
    parser.add_argument(
        "--log-level",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        default="INFO",
        help="Logging level",
    )

    args = parser.parse_args()

    # Setup logging
    setup_logging(level=args.log_level)

    # Create runner
    runner = ExperimentRunner()

    # Determine categories
    categories = None
    if args.category:
        categories = [SycophancyCategory(args.category)]

    if args.compare:
        if not args.intervention:
            print("Error: --intervention required for comparison mode")
            sys.exit(1)

        runner.compare_baseline_intervention(
            intervention_type=InterventionType(args.intervention),
            categories=categories,
            runs_per_scenario=args.runs,
            model_provider=args.model,
        )
    else:
        # Single experiment
        exp_config = ExperimentConfig(
            model_provider=args.model,
            categories=categories or list(SycophancyCategory),
            intervention_type=InterventionType(args.intervention) if args.intervention else None,
            runs_per_scenario=args.runs,
            temperature=args.temperature,
        )
        runner.run(exp_config)


if __name__ == "__main__":
    main()
