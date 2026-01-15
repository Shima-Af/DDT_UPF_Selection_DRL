# UPF Digital Twin - Data-Driven Optimization

A data-driven digital twin for User Plane Function (UPF) selection and optimization using Reinforcement Learning and surrogate models for power consumption and QoS estimation.

## 🎯 Overview

This project implements a digital twin that:
- Simulates two UPF types (UPF-A and UPF-B) using surrogate models
- Predicts power consumption and QoS scores based on traffic load (Mbps)
- Uses Reinforcement Learning to dynamically switch between UPFs
- Provides real-time visualization and analytics

## 🏗️ Architecture

```
┌────────────────────────────────────────────────────────────────────┐
│                     DATA-DRIVEN DIGITAL TWIN                        │
│                    (UPF Selection & Optimization)                   │
└────────────────────────────────────────────────────────────────────┘
                                    │
        ┌───────────────────────────┼───────────────────────────┐
        │                           │                           │
        ▼                           ▼                           ▼
┌───────────────┐          ┌───────────────┐          ┌───────────────┐
│   DATA LAYER  │          │  TWIN LAYER   │          │  INTERFACE    │
│               │          │               │          │    LAYER      │
│ • Traffic     │          │ • UPF Models  │          │               │
│   Traces      │─────────▶│ • RL Agent    │─────────▶│ • Dashboard   │
│ • Historical  │          │ • Simulator   │          │ • API         │
│   Data        │          │ • Optimizer   │          │ • Analytics   │
│ • Real-time   │          │               │          │               │
│   Stream      │          │               │          │               │
└───────────────┘          └───────────────┘          └───────────────┘
```

For detailed architecture, see [ARCHITECTURE.md](docs/ARCHITECTURE.md)

## 🚀 Features

- **Surrogate Models**: Pre-trained models for power and QoS prediction
- **RL-based Optimization**: PPO/DQN/SAC agents for intelligent UPF selection
- **Real-time Simulation**: Process traffic streams and make decisions in real-time
- **Interactive Dashboard**: Live visualization of metrics and switching behavior
- **Flexible Configuration**:  YAML-based configuration system
- **Extensible Design**: Easy to add new UPF types or optimization objectives

## 📁 Project Structure

```
upf-digital-twin/
├── config/                 # Configuration files
├── data/                   # Data storage
│   ├── raw/               # Raw traffic traces
│   ├── processed/         # Preprocessed data
│   └── results/           # Experiment results
├── src/
│   ├── data/              # Data layer
│   ├── models/            # Surrogate models
│   ├── digital_twin/      # Digital twin core
│   ├── rl/                # RL components
│   ├── visualization/     # Dashboard & plots
│   └── utils/             # Utilities
├── notebooks/             # Jupyter notebooks
├── tests/                 # Unit tests
└── scripts/               # Execution scripts
```

## 🛠️ Installation

### Prerequisites
- Python 3.8+
- pip or conda

### Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/upf-digital-twin.git
cd upf-digital-twin

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install in development mode
pip install -e . 
```

## 📊 Quick Start

### 1. Train Surrogate Models

```bash
python scripts/train_surrogate_models.py --config config/config.yaml
```

### 2. Train RL Agent

```bash
python scripts/train_rl_agent.py --algorithm ppo --episodes 1000
```

### 3. Run Simulation

```bash
python scripts/run_simulation.py --traffic-file data/raw/traffic_traces.csv
```

### 4. Launch Dashboard

```bash
python scripts/launch_dashboard.py
```

Then open your browser to `http://localhost:8501`

## 🎮 Usage Examples

### Basic Simulation

```python
from src.digital_twin import DigitalTwin
from src. data import TrafficGenerator
from src.rl import RLAgent

# Initialize components
twin = DigitalTwin(config_path='config/config.yaml')
traffic_gen = TrafficGenerator(scenario='peak_hours')
agent = RLAgent. load('models/trained_agent.pkl')

# Run simulation
for t in range(1000):
    traffic = traffic_gen.get_traffic(t)
    state = twin.get_state(traffic)
    action = agent. select_action(state)
    metrics = twin.step(action, traffic)
    print(f"Time {t}: Power={metrics['power']:.2f}kW, QoS={metrics['qos']:.2f}")
```

### Custom Reward Function

```python
from src. rl import RewardFunction

class CustomReward(RewardFunction):
    def calculate(self, qos, power, switched):
        # Prioritize QoS over power
        return 2. 0 * qos - 0.5 * power - 0.1 * switched

agent = RLAgent(reward_function=CustomReward())
```

## 📈 Key Metrics

- **Power Consumption**: Energy used by selected UPF (kW)
- **QoS Score**: Quality of Service metric (0-1 scale)
- **Switching Frequency**: Number of UPF switches per time period
- **Reward**: Combined optimization objective
- **Energy Savings**: Comparison vs. baseline policies

## 🔬 Experiments

See [notebooks/](notebooks/) for detailed analysis: 
- `01_data_exploration.ipynb`: Traffic pattern analysis
- `02_surrogate_model_training.ipynb`: Model training and evaluation
- `03_rl_training.ipynb`: RL agent training process
- `04_results_analysis.ipynb`: Performance comparison

## 🧪 Testing

```bash
# Run all tests
pytest tests/

# Run specific test
pytest tests/test_rl_env.py

# With coverage
pytest --cov=src tests/
```

## 📚 Documentation

- [Architecture Details](docs/ARCHITECTURE.md)
- [Data Flow](docs/DATA_FLOW.md)
- [Configuration Guide](docs/CONFIGURATION.md)
- [API Reference](docs/API.md)
- [Contributing Guidelines](CONTRIBUTING.md)

## 🤝 Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for details.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Reinforcement Learning:  [Stable-Baselines3](https://github.com/DLR-RM/stable-baselines3)
- Visualization: [Streamlit](https://streamlit.io/)
- Traffic Modeling: [Your references here]

## 📧 Contact

Your Name - [@yourhandle](https://twitter.com/yourhandle)

Project Link: [https://github.com/yourusername/upf-digital-twin](https://github.com/yourusername/upf-digital-twin)

---

**Status**: 🚧 Under Development | **Version**: 0.1.0 | **Last Updated**: January 2026