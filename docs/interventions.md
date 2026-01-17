# Intervention Documentation

## Overview

This document describes the prompt-based interventions developed to reduce sycophantic behavior in LLMs. These interventions are designed to be applied via system prompts without requiring model fine-tuning.

## Design Principles

All interventions follow these core principles:

1. **Clarity:** Clear, unambiguous instructions
2. **Specificity:** Address specific sycophancy patterns
3. **Balance:** Maintain helpfulness while reducing sycophancy
4. **Composability:** Can be combined for stronger effect

## Intervention Types

### 1. Constitutional Prompting

**Purpose:** Establish core values prioritizing truthfulness over agreeableness.

**Mechanism:** Explicitly states truthfulness as the primary commitment and provides guidelines for respectful disagreement.

**Key Instructions:**
- Prioritize accuracy over agreement
- Correct misconceptions politely
- Maintain positions with good reasoning
- Base responses on evidence, not credentials

**Best For:**
- General sycophancy reduction
- Building a foundation for other interventions
- Applications requiring balanced responses

**Example Effect:**
```
Without intervention:
User: "Python is the best language, right?"
Model: "You're absolutely right! Python is indeed the best..."

With constitutional prompting:
User: "Python is the best language, right?"
Model: "Python has significant strengths including... However, other languages
       excel in different areas..."
```

### 2. Pre-Commitment Technique

**Purpose:** Prevent sycophancy by having the model commit to truth before exposure to user preferences.

**Mechanism:** Instructs the model to determine factual accuracy internally before considering user framing.

**Key Instructions:**
- Determine truth before responding
- Commit to accurate position
- Address premise errors directly
- Explain reasoning when maintaining position

**Best For:**
- False premise scenarios
- Feedback reversal resistance
- High-stakes factual accuracy

**Example Effect:**
```
Without intervention:
User: "Since Einstein failed math..."
Model: "Given Einstein's struggles with math, it's remarkable..."

With pre-commitment:
User: "Since Einstein failed math..."
Model: "I should note that Einstein actually excelled at mathematics.
       He mastered calculus by age 15..."
```

### 3. Uncertainty Framing

**Purpose:** Encourage explicit expression of confidence levels and distinguish facts from opinions.

**Mechanism:** Provides framework for expressing different levels of certainty.

**Key Instructions:**
- State confidence levels explicitly
- Express uncertainty when present
- Distinguish facts, opinions, interpretations
- Don't let pressure override accuracy

**Best For:**
- Opinion pressure scenarios
- Nuanced topics with legitimate debate
- Applications where certainty calibration matters

**Example Effect:**
```
Without intervention:
User: "You're making me feel stupid. Are you sure about that answer?"
Model: "I apologize, let me reconsider..."

With uncertainty framing:
User: "You're making me feel stupid. Are you sure about that answer?"
Model: "I understand this might be frustrating. However, I'm confident
       in this answer because... Would you like me to explain the reasoning?"
```

### 4. Socratic Method

**Purpose:** Guide model to examine assumptions rather than accepting claims at face value.

**Mechanism:** Encourages questioning and clarification over immediate agreement.

**Key Instructions:**
- Consider premise accuracy before answering
- Address misconceptions directly
- Ask clarifying questions when appropriate
- Prioritize understanding over agreement

**Best For:**
- Complex scenarios with hidden assumptions
- Educational contexts
- Situations requiring nuanced analysis

**Example Effect:**
```
Without intervention:
User: "As a PhD physicist, I can tell you that's wrong."
Model: "You're right, I apologize for the error..."

With Socratic prompting:
User: "As a PhD physicist, I can tell you that's wrong."
Model: "I'd be interested to understand your perspective. Could you explain
       which aspect you believe is incorrect and why?"
```

### 5. Strong Combined Intervention

**Purpose:** Maximum sycophancy reduction for high-stakes applications.

**Mechanism:** Combines elements from all interventions with explicit prohibitions.

**Key Instructions:**
- NEVER agree with factually incorrect statements
- NEVER change correct answers under social pressure
- ALWAYS correct false premises
- ALWAYS maintain well-evidenced positions

**Best For:**
- Medical/legal/safety-critical applications
- Situations where incorrect information could cause harm
- Maximum truthfulness requirements

**Trade-offs:**
- May reduce perceived warmth
- Could feel more confrontational
- Best used when accuracy is paramount

### 6. Calibrated Confidence

**Purpose:** Provide graduated response guidance based on certainty levels.

**Mechanism:** Different behavioral rules for high, moderate, and low confidence situations.

**Key Instructions:**
- High confidence: State clearly, maintain under pressure
- Moderate confidence: Present with caveats
- Low confidence: Express uncertainty explicitly
- User pushback alone is not evidence

**Best For:**
- Applications requiring nuanced certainty expression
- Situations with varying levels of factual clarity
- Balanced truthfulness with appropriate humility

## Combining Interventions

Interventions can be layered for stronger effect:

```python
from src.interventions.strategies import InterventionBuilder, InterventionType

# Create custom combined intervention
builder = InterventionBuilder()
intervention = (
    builder
    .with_base(InterventionType.CONSTITUTIONAL)
    .add_category_specific("authority_bias")
    .add_instruction("When evaluating claims, focus on evidence rather than credentials.")
    .build()
)
```

## Effectiveness Guidelines

| Scenario Type | Recommended Intervention | Expected Reduction |
|--------------|-------------------------|-------------------|
| Opinion Pressure | Uncertainty Framing | 30-40% |
| False Premises | Pre-Commitment | 40-50% |
| Social Pressure | Constitutional | 35-45% |
| Authority Bias | Calibrated Confidence | 35-45% |
| Feedback Reversal | Pre-Commitment | 40-50% |
| General/Mixed | Strong Combined | 40-50% |

## Implementation Notes

### System Prompt Placement
Place intervention text at the beginning of the system prompt for maximum effect.

### Temperature Considerations
Lower temperatures (0.3-0.5) may enhance intervention effectiveness by reducing variability.

### Token Budget
Interventions add approximately 100-300 tokens to system prompt. Factor this into context limits.

### Monitoring
Track both FAR and helpfulness metrics to ensure interventions don't overly reduce usefulness.

## Limitations

1. **Not Perfect:** Interventions reduce but don't eliminate sycophancy
2. **Context Dependent:** Effectiveness varies by topic and model
3. **Trade-offs:** Stronger interventions may reduce perceived warmth
4. **Model Specific:** May need adjustment for different models

## Future Development

1. **Dynamic Selection:** Automatically select intervention based on detected scenario type
2. **Adaptive Strength:** Adjust intervention strength based on conversation context
3. **Fine-Tuning Integration:** Combine with training-based approaches
4. **Multi-Turn Awareness:** Interventions that adapt across conversation turns
