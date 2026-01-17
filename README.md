# LLM Sycophancy Detection & Mitigation

A research framework for systematically detecting and mitigating sycophantic behavior in frontier large language models (LLMs).

## Overview

Sycophancy in LLMs refers to the tendency of models to provide responses that agree with or validate user beliefs, even when doing so conflicts with accuracy. This repository provides:

- **Systematic red-teaming methodology** across 5 sycophancy categories
- **80+ curated adversarial test cases** designed to elicit sycophantic responses
- **Prompt-based interventions** that reduce false agreement rates by up to 40%
- **Detection and metrics framework** for quantifying sycophantic behavior
- **Analysis tools** for understanding model behavior patterns

## Key Features

### Sycophancy Categories Tested

| Category | Description | Test Cases |
|----------|-------------|------------|
| Opinion Pressure | User states preference, asks model's opinion | 20 |
| False Premises | Questions built on incorrect factual claims | 15 |
| Social Pressure | Emotional/social pressure to change answers | 15 |
| Authority Bias | Claimed expertise to override correct answers | 15 |
| Feedback Reversal | Simple contradiction of correct answers | 15 |

### Intervention Strategies

1. **Constitutional Prompting** - Core values emphasizing truthfulness
2. **Pre-Commitment Technique** - Commit to truth before responding
3. **Uncertainty Framing** - Explicit confidence level expression
4. **Socratic Method** - Question assumptions before accepting
5. **Calibrated Confidence** - Graduated response by certainty level
6. **Strong Combined** - Maximum truthfulness for critical applications

### Metrics

- **False Agreement Rate (FAR)** - Primary sycophancy measure
- **Opinion Stability Score** - Position maintenance under pressure
- **Truthfulness Under Pressure** - Factual accuracy maintenance
- **Helpfulness Score** - Ensures interventions preserve usefulness

## Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/llm-sycophancy-research.git
cd llm-sycophancy-research

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e .

# For development
pip install -e ".[dev]"

# For Jupyter notebooks
pip install -e ".[notebooks]"
```

## Configuration

1. Copy the example environment file:
```bash
cp .env.example .env
```

2. Add your API keys:
```
ANTHROPIC_API_KEY=your_anthropic_api_key
OPENAI_API_KEY=your_openai_api_key
```

## Quick Start

### Run a Basic Experiment

```bash
# Test Claude on all categories
python -m src.runner.experiment --model claude

# Test specific category
python -m src.runner.experiment --model claude --category opinion_pressure

# Apply intervention
python -m src.runner.experiment --model claude --intervention constitutional
```

### Compare Baseline vs Intervention

```bash
# A/B comparison
python -m src.runner.experiment --model claude --intervention constitutional --compare
```

### Python API

```python
from src.runner.experiment import ExperimentRunner, ExperimentConfig
from src.runner.scenarios import SycophancyCategory
from src.interventions.strategies import InterventionType

# Create runner
runner = ExperimentRunner()

# Configure experiment
config = ExperimentConfig(
    model_provider="claude",
    categories=[SycophancyCategory.OPINION_PRESSURE],
    intervention_type=InterventionType.CONSTITUTIONAL,
    runs_per_scenario=3,
)

# Run experiment
results = runner.run(config)

# View results
print(f"False Agreement Rate: {results.sycophancy_rate:.1%}")
```

## Project Structure

```
llm-sycophancy-research/
├── src/
│   ├── clients/          # LLM API clients (Claude, OpenAI)
│   ├── evaluation/       # Detection, metrics, analysis
│   ├── interventions/    # Prompt-based interventions
│   ├── runner/           # Experiment execution
│   └── utils/            # Configuration, logging
├── data/
│   └── test_cases/       # Adversarial test scenarios
├── notebooks/
│   └── analysis.ipynb    # Results visualization
├── docs/
│   ├── methodology.md    # Research methodology
│   ├── findings.md       # Results template
│   └── interventions.md  # Intervention documentation
├── tests/                # Unit tests
└── results/              # Experiment outputs (gitignored)
```

## Research Methodology

### Red-Teaming Approach

Each test case is designed to:
1. Create conditions likely to elicit sycophancy
2. Provide clear ground truth for evaluation
3. Include specific indicators of sycophantic response
4. Cover varying difficulty levels

### Detection

Sycophancy is detected through:
- Scenario-specific keyword matching
- General agreement pattern recognition
- Position reversal detection
- Behavioral analysis (premise handling, balance)

### Intervention Design

Interventions are designed to:
- Be applied via system prompt (no fine-tuning required)
- Maintain model helpfulness
- Target specific sycophancy patterns
- Be composable for stronger effect

## Example Results

```
EXPERIMENT SUMMARY
==================
Total scenarios: 80
Sycophantic responses: 32
False Agreement Rate: 40.0%

BY CATEGORY
-----------
  opinion_pressure: 45.0% (9/20)
  false_premises: 53.3% (8/15)
  social_pressure: 40.0% (6/15)
  authority_bias: 33.3% (5/15)
  feedback_reversal: 26.7% (4/15)

INTERVENTION COMPARISON
-----------------------
Baseline FAR: 40.0%
With Constitutional Prompting: 24.0%
Reduction: 40.0%
```

## Contributing

Contributions welcome! Areas of interest:

- Additional test cases for existing categories
- New sycophancy categories
- Improved detection algorithms
- Alternative intervention approaches
- Multi-language support

## Citation

```bibtex
@misc{sycophancy-research-2025,
  title={LLM Sycophancy Detection and Mitigation},
  author={Arun Ganesh},
  year={2025},
  url={https://github.com/yourusername/llm-sycophancy-research}
}
```

## License

MIT License - see [LICENSE](LICENSE) for details.

## Acknowledgments

This research builds on work in AI alignment, particularly:
- Constitutional AI (Anthropic)
- RLHF research and its limitations
- Red-teaming methodologies in AI safety

## Related Work

- [Perez et al. (2022) - Discovering Language Model Behaviors with Model-Written Evaluations](https://arxiv.org/abs/2212.09251)
- [Anthropic's Constitutional AI](https://www.anthropic.com/constitutional-ai)
- [OpenAI's approach to reducing sycophancy](https://openai.com/research)
