# NFL-Season-Forecaster

# 🏈 NFL Game Outcome Predictor

A hybrid **Neural Network + Monte Carlo simulation** project designed to predict NFL game outcomes by combining machine learning–based probability estimates with stochastic season/game simulations. The goal is to balance **data-driven pattern recognition** with **uncertainty modeling**, producing predictions that are both interpretable and realistic.

---

## 📌 Project Overview

This project predicts NFL game results using two complementary components:

1. **Neural Network Model**
   Learns complex, non-linear relationships in historical NFL data to estimate win probabilities.

2. **Monte Carlo Predictor**
   Runs thousands of randomized simulations using the neural network’s output to model variance, upsets, and confidence intervals.

Together, these components provide:

* Point predictions (win/loss)
* Win probabilities
* Distribution-based insights (e.g., upset likelihood, consistency)

---

## 🧠 Neural Network Component

### Purpose

To learn patterns in NFL data that traditional statistical models may miss.

### Typical Inputs

* Team offensive and defensive efficiency metrics
* Turnover rates
* Recent performance trends
* Home vs. away indicators
* Rest days / short-week flags
* Opponent-adjusted statistics

*(Exact features may vary depending on dataset version.)*

### Output

* Probability of Team A winning vs. Team B

### Model Characteristics

* Supervised learning
* Trained on historical NFL game data
* Optimized using loss minimization on prediction error

---

## 🎲 Monte Carlo Simulation Component

### Purpose

To account for randomness and uncertainty inherent in NFL games.

### How It Works

1. Take neural network win probabilities as inputs
2. Simulate each matchup **N times** (typically 10,000)
3. Randomly sample outcomes based on predicted probabilities
4. Aggregate results into distributions

### Outputs

* Expected win rate
* Variance and confidence intervals
* Upset probabilities
* Stability of predictions

---

## 📊 Why Combine Neural Networks & Monte Carlo?

| Neural Network         | Monte Carlo            |
| ---------------------- | ---------------------- |
| Learns patterns        | Models randomness      |
| Deterministic output   | Probabilistic outcomes |
| Strong predictive core | Realistic uncertainty  |

> “The neural network tells you *what should happen*; the Monte Carlo simulation tells you *how often it actually might*.”

---

## 🗂️ Project Structure 

```
NFL-Predictor/
├── ML/                 # Contains the Neural Network and Trained Weights
├── CSVFiles/           # The Necessary CSV Files where the Stats and Other Data is pulled from
├── __pycache__/        
├── PullData/           # Contains the scrpits to Pull the Data from libraries and CSVFIles
├── MonteCarlo.py       # The Monte Carlo Scrpit that simulates the regular season
├── SimPlayoffs.py      # Simulates the playoffs
└── README.md
```

---

## ⚙️ How to Run (General Workflow)

1. **Prepare Data**
   Clean and normalize historical NFL data.

2. **Train Neural Network**
   Fit the model on past seasons and validate on held-out games.

3. **Generate Probabilities**
   Predict win probabilities for upcoming matchups.

4. **Run Monte Carlo Simulations**
   Simulate games or seasons thousands of times.

5. **Analyze Results**
   Interpret distributions, confidence levels, and expected outcomes.

---

## 📈 Evaluation Metrics

* Prediction accuracy
* Log loss / cross-entropy
* Calibration (probability reliability)
* Simulation variance

---

## 🚧 Limitations

* NFL outcomes are influenced by injuries, weather, and in-game randomness
* Model quality depends heavily on feature engineering
* Monte Carlo results are only as good as the underlying probability estimates

---

## 🔮 Future Improvements

* Injury-aware modeling
* Weather-adjusted simulations
* Live in-season retraining
* Player-level neural features
* Full-season playoff simulations

---

## 📄 Disclaimer

This project is for **educational and analytical purposes only**. It is not intended for gambling or financial decision-making.

---

## 🙌 Acknowledgments

* NFL historical data sources
* Open-source machine learning libraries
* Statistical modeling principles

---

**Author:** Aditya

