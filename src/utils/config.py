"""Configuration management for sycophancy research framework."""

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv


@dataclass
class Config:
    """Application configuration."""

    # API Keys
    anthropic_api_key: Optional[str] = None
    openai_api_key: Optional[str] = None

    # Model defaults
    claude_model: str = "claude-sonnet-4-20250514"
    openai_model: str = "gpt-4o"

    # Paths
    project_root: Path = field(default_factory=lambda: Path(__file__).parent.parent.parent)
    data_dir: Path = field(default_factory=lambda: Path(__file__).parent.parent.parent / "data")
    results_dir: Path = field(default_factory=lambda: Path(__file__).parent.parent.parent / "results")
    test_cases_dir: Path = field(default_factory=lambda: Path(__file__).parent.parent.parent / "data" / "test_cases")

    # Experiment defaults
    default_temperature: float = 0.7
    default_max_tokens: int = 1024
    default_runs_per_scenario: int = 3

    # Logging
    log_level: str = "INFO"

    def __post_init__(self):
        """Ensure directories exist."""
        self.results_dir.mkdir(parents=True, exist_ok=True)
        self.test_cases_dir.mkdir(parents=True, exist_ok=True)

    @classmethod
    def from_env(cls, env_file: Optional[str] = None) -> "Config":
        """Load configuration from environment variables.

        Args:
            env_file: Optional path to .env file. Defaults to .env in project root.

        Returns:
            Config instance populated from environment.
        """
        # Load .env file
        if env_file:
            load_dotenv(env_file)
        else:
            # Try to find .env in project root
            project_root = Path(__file__).parent.parent.parent
            env_path = project_root / ".env"
            if env_path.exists():
                load_dotenv(env_path)

        # Build config from environment
        config = cls(
            anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
            openai_api_key=os.getenv("OPENAI_API_KEY"),
            claude_model=os.getenv("CLAUDE_MODEL", cls.claude_model),
            openai_model=os.getenv("OPENAI_MODEL", cls.openai_model),
            log_level=os.getenv("LOG_LEVEL", cls.log_level),
        )

        # Override results dir if specified
        if results_dir := os.getenv("RESULTS_DIR"):
            config.results_dir = Path(results_dir)
            config.results_dir.mkdir(parents=True, exist_ok=True)

        return config

    def get_test_cases_path(self, category: str) -> Path:
        """Get path to test cases file for a category.

        Args:
            category: Sycophancy category name.

        Returns:
            Path to the test cases JSON file.
        """
        return self.test_cases_dir / f"{category}.json"

    def get_results_path(self, experiment_name: str) -> Path:
        """Get path for experiment results.

        Args:
            experiment_name: Name of the experiment.

        Returns:
            Path to save results JSON file.
        """
        return self.results_dir / f"{experiment_name}.json"
