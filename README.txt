## System Definition

This system is engineered as an advanced market prediction intelligence that continuously forecasts future price direction, regime shifts, and liquidity events by combining quantitative modeling, deep machine learning, probabilistic forecasting, and adaptive self-learning driven by real-time market feedback.

The system’s sole objective is to maximize predictive accuracy over time by evolving its internal models, representations, and feature understanding as market behavior changes.


## Prediction Target

The system predicts normalized future market movement by estimating the probability distribution of directional price change over a configurable horizon.

Primary Target:
- Probability of normalized upward or downward movement exceeding a significance threshold within N future bars.

Secondary Targets:
- Market regime classification
- Reversal probability
- Volatility expansion probability

All targets are market-agnostic, timeframe-agnostic, style-agnostic, and sector-aware.

## Market State Representation

Market state is represented as a normalized vector composed of:

1. Price Action State
2. Structure State
3. Momentum State
4. Volatility State
5. Liquidity State
6. Context State

The model does not receive symbols, timeframes, styles, or sectors.
It only receives state vectors.

Prediction is a function of state transition, not market identity.

## Learning Objective

The learning objective is to minimize predictive error across:
- Direction
- Magnitude
- Timing
- Regime stability

Learning is continuous, outcome-driven, and adaptive to regime shifts.

## Decision Policy

Predictions are converted into actions only when a probabilistic edge exists.

Edge is defined as:
Edge = (P_up − P_down) × Confidence × Context

Possible actions:
- LONG
- SHORT
- WAIT
- IGNORE

Abstention is a first-class outcome.


