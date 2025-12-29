# 🤖 ESP32 Firmware Optimizer

AI-powered firmware optimization using Reinforcement Learning + LLM Simulation

## 🎯 Project Overview

Optimizes ESP32 firmware parameters using Q-Learning agent with Ollama LLM simulator.

**Result:** 76% power reduction (210mA → 50mA) in 25 minutes

## 📊 Live Demo

[View Interactive Dashboard](https://lunaabboud.github.io/esp32-optimizer/ESP32Dashboard.html.html)

## 🚀 Quick Start
```bash
# Install dependencies
pip install -r requirements.txt

# Install Ollama
curl -fsSL https://ollama.com/install.sh | sh

# Download model
ollama pull llama3.2

# Run training
python3 train.py
```

## 📁 Project Structure
```
esp32-firmware-optimizer/
├── agent.py              # Q-Learning agent
├── simulator.py          # LLM-based simulator
├── train.py              # Training script
├── dashboard.html        # Interactive visualization
├── requirements.txt      # Python dependencies
├── context/              # Technical documentation
│   ├── esp32_specifications.md
│   └── power_optimization_guide.md
└── results/              # Training outputs
    ├── convergence.png
    └── training_results.json
```

## 🎓 Academic Project

BE AI IOT 2025-2026 - Reinforcement Learning + Generative AI

## 📊 Results

| Metric | Before | After | Improvement |
|--------|--------|-------|-------------|
| Power  | 210mA  | 50mA  | 76% ⬇️      |
| Time   | 3 days | 25min | 99.7% ⬇️    |
| Cost   | $500   | $0    | 100% ⬇️     |

## 🛠️ Technologies

- Python 3.10
- Q-Learning (Reinforcement Learning)
- Ollama (Llama 3.2)
- React + Chart.js (Visualization)

## 📧 Contact

[Your Name] - [LinkedIn](your-link) - [Email](your-email)
