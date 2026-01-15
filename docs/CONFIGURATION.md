# Configuration Guide

## Overview

The UPF Digital Twin uses YAML files for configuration management. This allows easy experimentation and deployment across different environments. 

## Configuration Files

```
config/
├── config.yaml                 # Main system configuration
├── rl_config.yaml             # RL-specific parameters
└── visualization_config.yaml   # Dashboard settings
```

## Main Configuration (`config. yaml`)

```yaml
# System Configuration
system:
  name:  "UPF Digital Twin"
  version: "0.1.0"
  log_level: "INFO"  # DEBUG, INFO, WARNING, ERROR
  seed: 42

# Data Configuration
data:
  traffic_source: "simulated"  # Options: real-time, simulated, replay
  traffic_file: "data/raw/traffic_traces.csv"
  sampling_rate: 1. 0  # seconds
  
  # Simulation parameters (if source='simulated')
  simulation:
    pattern: "daily"  # daily, weekly, random, custom
    base_load: 300.0  # Mbps
    peak_load: 800.0  # Mbps
    peak_hours: [9, 17]  # 9 AM - 5 PM
    noise_std: 50.0  # Mbps
    duration: 3600  # seconds (1 hour)

# Digital Twin Configuration
digital_twin:
  timestep: 1.0  # seconds
  state_history_window: 5  # Number of past timesteps to include in state
  
  # UPF Models
  upf_models: 
    upf_a:
      power_model: "models/upf_a_power. pkl"
      qos_model: "models/upf_a_qos.pkl"
      capacity: 600.0  # Mbps
      idle_power: 1.5  # kW
    
    upf_b:
      power_model: "models/upf_b_power.pkl"
      qos_model: "models/upf_b_qos.pkl"
      capacity: 800.0  # Mbps
      idle_power: 2.0  # kW

# Metrics Configuration
metrics:
  storage_backend: "csv"  # Options: csv, influxdb, postgresql
  storage_path: "data/results/"
  log_frequency: 1  # Log every N timesteps
  
  # Metrics to track
  tracked_metrics:
    - traffic_mbps
    - power_kw
    - qos_score
    - reward
    - selected_upf
    - switched

# Visualization
visualization:
  enabled: true
  dashboard_type: "streamlit"  # Options: streamlit, dash, none
  port: 8501
  update_frequency: 1.0  # Hz
  plot_history: 300  # Number of points to show on plots
```

## RL Configuration (`rl_config.yaml`)

```yaml
# Reinforcement Learning Configuration
rl:
  algorithm:  "PPO"  # Options:  PPO, DQN, SAC, A2C
  
  # Training Configuration
  training:
    total_timesteps: 100000
    learning_rate: 0.0003
    batch_size: 64
    n_epochs: 10
    gamma: 0.99  # Discount factor
    gae_lambda: 0.95  # For PPO
    clip_range: 0.2  # For PPO
    ent_coef: 0.01  # Entropy coefficient
    vf_coef: 0.5  # Value function coefficient
    max_grad_norm: 0.5
    
    # Experience replay (for DQN/SAC)
    buffer_size: 10000
    learning_starts: 1000
    target_update_interval: 1000
    
    # Exploration
    exploration_fraction: 0.1
    exploration_initial_eps: 1.0
    exploration_final_eps: 0.05
  
  # Network Architecture
  policy_network:
    type: "MlpPolicy"  # Multi-layer perceptron
    net_arch:
      - 64
      - 64
    activation: "tanh"
  
  # Reward Function
  reward: 
    qos_weight: 1.0      # α
    power_weight: 0.5    # β
    switch_penalty: 0.1  # γ
    
    # Normalization
    normalize_power: true
    power_max: 5.0  # kW
    
    # Constraints (optional)
    min_qos_threshold: 0.7  # Penalize if QoS < 0.7
    qos_violation_penalty: -1.0
  
  # Checkpointing
  checkpoint:
    save_frequency: 10000  # Save every N steps
    save_path: "models/checkpoints/"
    keep_last_n: 5  # Keep last 5 checkpoints

# Evaluation
evaluation:
  enabled: true
  frequency: 5000  # Evaluate every N training steps
  n_eval_episodes: 10
  deterministic: true  # Use deterministic policy for evaluation
```

## Visualization Configuration (`visualization_config.yaml`)

```yaml
# Dashboard Configuration
dashboard:
  title: "UPF Digital Twin Monitor"
  theme: "dark"  # Options: light, dark
  refresh_rate: 1000  # milliseconds
  
  # Layout
  layout:
    rows: 3
    columns: 2
  
  # Components
  components:
    # Traffic plot
    - type: "line_chart"
      title: "Traffic Load (Mbps)"
      position: [0, 0]
      size: [2, 1]  # Spans 2 columns
      data_key: "traffic_mbps"
      window:  300  # Show last 300 points
      y_range: [0, 1000]
    
    # UPF indicator
    - type: "indicator"
      title: "Active UPF"
      position:  [0, 1]
      size: [1, 1]
      data_key: "selected_upf"
      colors: 
        "UPF-A": "#3498db"
        "UPF-B": "#e74c3c"
    
    # Switching timeline
    - type: "timeline"
      title: "Switching Timeline"
      position: [1, 1]
      size: [1, 1]
      data_key: "selected_upf"
      window: 300
    
    # Power gauge
    - type: "gauge"
      title: "Power (kW)"
      position: [0, 2]
      size: [1, 1]
      data_key: "power_kw"
      range: [0, 5]
      thresholds:
        green: [0, 2]
        yellow: [2, 3.5]
        red: [3.5, 5]
    
    # QoS gauge
    - type: "gauge"
      title: "QoS Score"
      position: [1, 2]
      size:  [1, 1]
      data_key: "qos_score"
      range: [0, 1]
      thresholds:
        red: [0, 0.5]
        yellow: [0.5, 0.8]
        green: [0.8, 1]
    
    # Reward gauge
    - type: "gauge"
      title: "Reward"
      position: [2, 2]
      size: [1, 1]
      data_key: "reward"
      range:  [-1, 1]
    
    # Cumulative metrics
    - type: "metrics_panel"
      title: "Cumulative Metrics"
      position: [2, 0]
      size: [2, 1]
      metrics:
        - label: "Total Energy"
          data_key: "cumulative_power"
          unit: "kWh"
          format: ". 2f"
        - label: "Energy Saved"
          data_key: "energy_saved"
          unit: "kWh"
          format:  ".2f"
        - label: "Average QoS"
          data_key: "avg_qos"
          format: ".3f"
        - label: "QoS Violations"
          data_key: "qos_violations"
          format: "d"
        - label: "Total Switches"
          data_key: "cumulative_switches"
          format: "d"
        - label: "Avg Switch Time"
          data_key:  "avg_switch_time"
          unit: "s"
          format: ".1f"

# Plotting Configuration
plots:
  style: "seaborn"
  figure_size: [12, 6]
  dpi: 100
  font_size: 12
  
  colors:
    upf_a: "#3498db"
    upf_b: "#e74c3c"
    power: "#f39c12"
    qos: "#2ecc71"
    reward: "#9b59b6"
    traffic: "#34495e"
```

## Environment-Specific Configurations

### Development (`config/dev.yaml`)
```yaml
system:
  log_level: "DEBUG"

data:
  simulation:
    duration: 600  # 10 minutes for quick testing

visualization:
  enabled: true
  update_frequency: 10.0  # Faster updates

rl:
  training:
    total_timesteps:  10000  # Shorter training
    checkpoint: 
      save_frequency: 1000
```

### Production (`config/prod.yaml`)
```yaml
system:
  log_level: "WARNING"

data:
  traffic_source: "real-time"
  # Real-time data connection details
  connection:
    host: "data-stream.example.com"
    port: 9092
    topic: "upf_traffic"

visualization:
  enabled: true
  update_frequency: 1.0

metrics:
  storage_backend: "influxdb"
  connection:
    host: "influxdb.example.com"
    port: 8086
    database: "upf_metrics"
```

## Loading Configuration

```python
# src/utils/config_loader.py
import yaml
from pathlib import Path
from typing import Dict, Any

class ConfigLoader: 
    def __init__(self, config_path: str = "config/config.yaml"):
        self.config_path = Path(config_path)
        self.config = self. load()
    
    def load(self) -> Dict[str, Any]:
        """Load configuration from YAML file."""
        with open(self.config_path, 'r') as f:
            config = yaml.safe_load(f)
        return config
    
    def get(self, key_path: str, default: Any = None) -> Any:
        """
        Get configuration value using dot notation.
        
        Example:
            config.get('rl.training.learning_rate')
        """
        keys = key_path.split('.')
        value = self.config
        
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default
        
        return value
    
    def override(self, overrides: Dict[str, Any]):
        """Override configuration values."""
        for key_path, value in overrides.items():
            self._set_nested(key_path, value)
    
    def _set_nested(self, key_path: str, value: Any):
        """Set nested dictionary value using dot notation."""
        keys = key_path.split('.')
        d = self.config
        
        for key in keys[:-1]: 
            if key not in d:
                d[key] = {}
            d = d[key]
        
        d[keys[-1]] = value

# Usage
config = ConfigLoader('config/config.yaml')
learning_rate = config.get('rl.training.learning_rate')
```

## Command-Line Overrides

```bash
# Override configuration from command line
python scripts/train_rl_agent.py \
    --config config/config.yaml \
    --override rl.training.learning_rate=0.001 \
    --override rl. algorithm=DQN \
    --override system.seed=123
```

## Configuration Validation

```python
# src/utils/config_validator.py
from pydantic import BaseModel, validator
from typing import List, Literal

class TrafficConfig(BaseModel):
    traffic_source: Literal['real-time', 'simulated', 'replay']
    sampling_rate: float
    
    @validator('sampling_rate')
    def validate_sampling_rate(cls, v):
        if v <= 0:
            raise ValueError('sampling_rate must be positive')
        return v

class RLTrainingConfig(BaseModel):
    total_timesteps: int
    learning_rate: float
    batch_size: int
    gamma: float
    
    @validator('gamma')
    def validate_gamma(cls, v):
        if not 0 <= v <= 1:
            raise ValueError('gamma must be in [0, 1]')
        return v

# Validate configuration
def validate_config(config: dict) -> bool:
    try:
        traffic_config = TrafficConfig(**config['data'])
        rl_config = RLTrainingConfig(**config['rl']['training'])
        return True
    except Exception as e: 
        logger.error(f"Configuration validation failed: {e}")
        return False
```

---

**Last Updated**: January 2026