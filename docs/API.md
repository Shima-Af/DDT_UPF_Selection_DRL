# API Reference

## Overview

This document provides detailed API reference for the UPF Digital Twin components.

## Table of Contents

1. [Digital Twin Core](#digital-twin-core)
2. [Surrogate Models](#surrogate-models)
3. [RL Components](#rl-components)
4. [Data Layer](#data-layer)
5. [Visualization](#visualization)
6. [Utilities](#utilities)

---

## Digital Twin Core

### `DigitalTwin`

Main orchestrator for the digital twin system.

```python
from src.digital_twin import DigitalTwin

twin = DigitalTwin(config_path='config/config.yaml')
```

#### Constructor

```python
DigitalTwin(
    config_path: str = 'config/config.yaml',
    mode: str = 'inference'
)
```

**Parameters:**
- `config_path` (str): Path to configuration file
- `mode` (str): Operation mode - 'inference' or 'training'

**Returns:**
- `DigitalTwin` instance

#### Methods

##### `initialize()`

Initialize all components (models, state manager, etc.)

```python
twin.initialize()
```

**Returns:** `None`

##### `step(traffic:  float, action: Optional[int] = None)`

Execute one simulation timestep. 

```python
metrics = twin.step(traffic=450.5, action=1)
```

**Parameters:**
- `traffic` (float): Current traffic load in Mbps
- `action` (Optional[int]): Action to take (0=UPF-A, 1=UPF-B). If None, uses RL agent

**Returns:** `dict` with keys:
```python
{
    'power':  float,          # Power consumption (kW)
    'qos':  float,            # QoS score [0-1]
    'reward': float,         # Reward value
    'selected_upf':  str,     # 'UPF-A' or 'UPF-B'
    'switched': bool,        # Whether UPF changed
    'state': np.ndarray      # Current state vector
}
```

##### `reset()`

Reset the digital twin to initial state. 

```python
initial_state = twin.reset()
```

**Returns:** `np.ndarray` - Initial state vector

##### `run_simulation(duration: int)`

Run complete simulation for specified duration.

```python
results = twin.run_simulation(duration=3600)
```

**Parameters:**
- `duration` (int): Simulation duration in timesteps

**Returns:** `pd.DataFrame` with columns:
- `timestep`, `traffic_mbps`, `selected_upf`, `power_kw`, `qos_score`, `reward`

##### `get_state()`

Get current state of the digital twin.

```python
state = twin.get_state()
```

**Returns:** `dict` with current metrics and state

##### `save(path: str)`

Save digital twin state to disk.

```python
twin.save('checkpoints/twin_state.pkl')
```

##### `load(path: str)`

Load digital twin state from disk. 

```python
twin = DigitalTwin.load('checkpoints/twin_state.pkl')
```

---

### `StateManager`

Manages system state and history.

```python
from src.digital_twin import StateManager

state_mgr = StateManager(history_window=5)
```

#### Methods

##### `build_state(traffic: float)`

Construct state vector from current and historical data.

```python
state = state_mgr.build_state(traffic=450.5)
```

**Parameters:**
- `traffic` (float): Current traffic in Mbps

**Returns:** `np.ndarray` - State vector of shape (state_dim,)

##### `update(action: int, power: float, qos: float)`

Update state after action execution.

```python
state_mgr.update(action=1, power=3.2, qos=0.89)
```

**Parameters:**
- `action` (int): Executed action (0 or 1)
- `power` (float): Resulting power consumption
- `qos` (float): Resulting QoS score

**Returns:** `None`

##### `get_history(metric:  str, window: int)`

Get historical values for a metric.

```python
power_history = state_mgr. get_history('power', window=10)
```

**Parameters:**
- `metric` (str): Metric name ('traffic', 'power', 'qos')
- `window` (int): Number of past timesteps

**Returns:** `list` - Historical values

---

## Surrogate Models

### `BaseModel`

Abstract base class for surrogate models.

```python
from src.models import BaseModel

class CustomModel(BaseModel):
    def predict(self, traffic: float) -> float:
        # Implementation
        pass
```

#### Required Methods

##### `predict(traffic: float)`

Predict output for given traffic. 

**Parameters:**
- `traffic` (float): Traffic load in Mbps

**Returns:** `float` - Predicted value

##### `predict_batch(traffic: np.ndarray)`

Batch prediction for multiple traffic values.

**Parameters:**
- `traffic` (np.ndarray): Array of traffic loads

**Returns:** `np.ndarray` - Predicted values

##### `train(X: np.ndarray, y: np.ndarray)`

Train the model on data.

**Parameters:**
- `X` (np.ndarray): Input features (traffic)
- `y` (np.ndarray): Target values

**Returns:** `dict` - Training metrics

##### `save(path: str)`

Save model to disk.

##### `load(path: str)`

Load model from disk.

---

### `UPFModel`

Complete UPF surrogate model (power + QoS).

```python
from src.models import UPFModel

upf_a = UPFModel. load('models/upf_a.pkl')
```

#### Methods

##### `predict_power(traffic: float)`

Predict power consumption. 

```python
power = upf_a.predict_power(450.5)
# Returns: 3.2
```

**Parameters:**
- `traffic` (float): Traffic in Mbps

**Returns:** `float` - Power in kW

##### `predict_qos(traffic: float)`

Predict QoS score.

```python
qos = upf_a.predict_qos(450.5)
# Returns: 0.89
```

**Parameters:**
- `traffic` (float): Traffic in Mbps

**Returns:** `float` - QoS score [0-1]

##### `predict_both(traffic: float)`

Predict both power and QoS. 

```python
power, qos = upf_a.predict_both(450.5)
# Returns: (3.2, 0.89)
```

**Parameters:**
- `traffic` (float): Traffic in Mbps

**Returns:** `tuple` - (power, qos)

---

## RL Components

### `RLAgent`

Reinforcement learning agent for UPF selection.

```python
from src.rl import RLAgent

agent = RLAgent(
    algorithm='PPO',
    state_dim=10,
    action_dim=2,
    config=config
)
```

#### Constructor

```python
RLAgent(
    algorithm: str = 'PPO',
    state_dim: int = 10,
    action_dim: int = 2,
    config: dict = None
)
```

**Parameters:**
- `algorithm` (str): RL algorithm ('PPO', 'DQN', 'SAC')
- `state_dim` (int): State vector dimension
- `action_dim` (int): Number of actions
- `config` (dict): RL configuration

#### Methods

##### `select_action(state: np.ndarray, deterministic: bool = False)`

Select action using policy. 

```python
action = agent.select_action(state, deterministic=True)
```

**Parameters:**
- `state` (np.ndarray): State vector
- `deterministic` (bool): Use deterministic policy (default: False)

**Returns:** `int` - Selected action

##### `train()`

Perform one training update.

```python
train_metrics = agent.train()
# Returns: {'loss': 0.123, 'entropy': 0.456}
```

**Returns:** `dict` - Training metrics

##### `store_transition(state, action, reward, next_state, done)`

Store experience in replay buffer.

```python
agent.store_transition(state, action, reward, next_state, done=False)
```

**Parameters:**
- `state` (np.ndarray): Current state
- `action` (int): Action taken
- `reward` (float): Reward received
- `next_state` (np.ndarray): Next state
- `done` (bool): Episode termination flag

**Returns:** `None`

##### `save(path: str)`

Save agent to disk.

```python
agent.save('models/trained_agent.pkl')
```

##### `load(path: str)`

Load agent from disk.

```python
agent = RLAgent. load('models/trained_agent. pkl')
```

---

### `Environment`

Gym-compatible environment for RL training.

```python
from src. rl import Environment

env = Environment(config=config)
```

#### Methods

##### `reset()`

Reset environment to initial state.

```python
state = env.reset()
```

**Returns:** `np.ndarray` - Initial state

##### `step(action: int)`

Execute action and observe result.

```python
next_state, reward, done, info = env.step(action=1)
```

**Parameters:**
- `action` (int): Action to execute

**Returns:** `tuple`
- `next_state` (np.ndarray): Next state
- `reward` (float): Reward
- `done` (bool): Episode done flag
- `info` (dict): Additional info

##### `render(mode: str = 'human')`

Render environment state.

```python
env.render()
```

**Parameters:**
- `mode` (str): Render mode ('human', 'rgb_array')

---

### `RewardFunction`

Calculates rewards for state-action pairs.

```python
from src.rl import RewardFunction

reward_fn = RewardFunction(alpha=1.0, beta=0.5, gamma=0.1)
```

#### Constructor

```python
RewardFunction(
    alpha: float = 1.0,
    beta: float = 0.5,
    gamma: float = 0.1
)
```

**Parameters:**
- `alpha` (float): QoS weight
- `beta` (float): Power weight
- `gamma` (float): Switching penalty

#### Methods

##### `calculate(qos: float, power: float, switched: bool)`

Calculate reward.

```python
reward = reward_fn.calculate(qos=0.89, power=3.2, switched=False)
```

**Parameters:**
- `qos` (float): QoS score [0-1]
- `power` (float): Power consumption (kW)
- `switched` (bool): Whether UPF switched

**Returns:** `float` - Reward value

---

## Data Layer

### `TrafficGenerator`

Generates or loads traffic data.

```python
from src.data import TrafficGenerator

traffic_gen = TrafficGenerator(
    source='simulated',
    pattern='daily'
)
```

#### Constructor

```python
TrafficGenerator(
    source: str = 'simulated',
    pattern: str = 'daily',
    config:  dict = None
)
```

**Parameters:**
- `source` (str): Data source ('simulated', 'replay', 'real-time')
- `pattern` (str): Traffic pattern ('daily', 'weekly', 'random')
- `config` (dict): Additional configuration

#### Methods

##### `get_traffic(timestep: int)`

Get traffic at specific timestep.

```python
traffic = traffic_gen.get_traffic(100)
# Returns: 450.5
```

**Parameters:**
- `timestep` (int): Timestep index

**Returns:** `float` - Traffic in Mbps

##### `get_batch(timesteps: List[int])`

Get multiple traffic values.

```python
traffic_batch = traffic_gen.get_batch([100, 101, 102])
# Returns: [450.5, 460.2, 455.8]
```

**Parameters:**
- `timesteps` (List[int]): List of timestep indices

**Returns:** `List[float]` - Traffic values

##### `reset()`

Reset generator to initial state.

```python
traffic_gen.reset()
```

---

### `DataLoader`

Loads and preprocesses datasets.

```python
from src.data import DataLoader

loader = DataLoader('data/raw/traffic_traces.csv')
```

#### Methods

##### `load(path: str)`

Load data from file.

```python
data = loader.load('data/raw/traffic_traces.csv')
```

**Parameters:**
- `path` (str): File path

**Returns:** `pd.DataFrame`

##### `preprocess(data: pd.DataFrame)`

Preprocess data. 

```python
processed = loader.preprocess(data)
```

**Parameters:**
- `data` (pd.DataFrame): Raw data

**Returns:** `pd.DataFrame` - Processed data

##### `split(data: pd.DataFrame, train_ratio: float = 0.8)`

Split data into train/test sets.

```python
train, test = loader.split(data, train_ratio=0.8)
```

**Parameters:**
- `data` (pd.DataFrame): Data to split
- `train_ratio` (float): Train set ratio

**Returns:** `tuple` - (train_data, test_data)

---

## Visualization

### `Dashboard`

Main dashboard controller.

```python
from src.visualization import Dashboard

dashboard = Dashboard(config=config)
```

#### Methods

##### `initialize()`

Initialize dashboard components.

```python
dashboard.initialize()
```

##### `update(metrics: dict)`

Update dashboard with new metrics.

```python
dashboard.update({
    'traffic_mbps': 450.5,
    'power_kw': 3.2,
    'qos_score': 0.89,
    'selected_upf': 'UPF-B'
})
```

**Parameters:**
- `metrics` (dict): Latest metrics

**Returns:** `None`

##### `run()`

Start dashboard server.

```python
dashboard.run()
```

---

### `Plotter`

Generate plots and visualizations.

```python
from src.visualization import Plotter

plotter = Plotter(style='seaborn')
```

#### Methods

##### `plot_traffic(data: pd.DataFrame)`

Plot traffic time series.

```python
fig = plotter.plot_traffic(results_df)
```

**Parameters:**
- `data` (pd.DataFrame): Data with 'traffic_mbps' column

**Returns:** `matplotlib.figure.Figure`

##### `plot_comparison(data:  pd.DataFrame, metrics: List[str])`

Plot comparison of multiple metrics.

```python
fig = plotter.plot_comparison(
    results_df,
    metrics=['power_kw', 'qos_score']
)
```

**Parameters:**
- `data` (pd.DataFrame): Results data
- `metrics` (List[str]): Metrics to plot

**Returns:** `matplotlib.figure.Figure`

##### `plot_switching_timeline(data: pd.DataFrame)`

Plot UPF switching timeline.

```python
fig = plotter.plot_switching_timeline(results_df)
```

**Parameters:**
- `data` (pd.DataFrame): Data with 'selected_upf' column

**Returns:** `matplotlib.figure.Figure`

---

## Utilities

### `Logger`

Custom logging utilities.

```python
from src.utils import Logger

logger = Logger(name='upf_twin', level='INFO')
```

#### Methods

##### `info(message: str)`
##### `debug(message: str)`
##### `warning(message: str)`
##### `error(message: str)`

Log messages at different levels.

```python
logger.info("Simulation started")
logger.error("Model loading failed")
```

---

### `ConfigLoader`

Load and manage configurations.

```python
from src.utils import ConfigLoader

config = ConfigLoader('config/config.yaml')
```

#### Methods

##### `get(key_path: str, default: Any = None)`

Get configuration value.

```python
learning_rate = config.get('rl.training.learning_rate', default=0.001)
```

**Parameters:**
- `key_path` (str): Dot-separated key path
- `default` (Any): Default value if key not found

**Returns:** Configuration value

##### `override(overrides: dict)`

Override configuration values.

```python
config.override({
    'rl.training.learning_rate': 0.0001,
    'system.seed': 123
})
```

**Parameters:**
- `overrides` (dict): Key-value pairs to override

**Returns:** `None`

---

## REST API Endpoints

If running the API server:

### Start Server

```bash
python scripts/run_api_server.py --port 8000
```

### Endpoints

#### `POST /api/v1/predict`

Get predictions for given traffic.

**Request:**
```json
{
    "traffic": 450.5,
    "upf_type": "UPF-A"
}
```

**Response:**
```json
{
    "power": 3.2,
    "qos": 0.89,
    "timestamp": "2026-01-15T14:30:00Z"
}
```

#### `POST /api/v1/step`

Execute one simulation step.

**Request:**
```json
{
    "traffic": 450.5,
    "action": 1
}
```

**Response:**
```json
{
    "power": 3.2,
    "qos": 0.89,
    "reward": 0.57,
    "selected_upf": "UPF-B",
    "switched": false,
    "state": [0.45, 0.42, ...]
}
```

#### `GET /api/v1/metrics`

Get current metrics.

**Response:**
```json
{
    "current":  {
        "traffic": 450.5,
        "power":  3.2,
        "qos": 0.89
    },
    "cumulative": {
        "total_energy": 32.5,
        "total_switches": 12
    }
}
```

#### `POST /api/v1/reset`

Reset simulation.

**Response:**
```json
{
    "status": "reset",
    "initial_state": [0.0, 0.0, ...]
}
```

---

## Examples

### Complete Workflow Example

```python
from src.digital_twin import DigitalTwin
from src.data import TrafficGenerator
from src.rl import RLAgent
from src.visualization import Plotter
import pandas as pd

# 1. Initialize components
twin = DigitalTwin(config_path='config/config.yaml')
twin.initialize()

traffic_gen = TrafficGenerator(source='simulated', pattern='daily')
agent = RLAgent. load('models/trained_agent. pkl')

# 2. Run simulation
results = []
for t in range(3600):
    # Get traffic
    traffic = traffic_gen.get_traffic(t)
    
    # Agent selects action
    state = twin.get_state()['state']
    action = agent. select_action(state, deterministic=True)
    
    # Execute step
    metrics = twin.step(traffic, action)
    results.append({
        'timestep': t,
        'traffic': traffic,
        **metrics
    })

# 3.  Analyze results
results_df = pd.DataFrame(results)

print(f"Total Energy: {results_df['power'].sum() * twin.config. timestep / 3600:.2f} kWh")
print(f"Average QoS: {results_df['qos'].mean():.3f}")
print(f"Total Switches: {results_df['switched'].sum()}")

# 4. Visualize
plotter = Plotter()
fig = plotter.plot_comparison(results_df, metrics=['power_kw', 'qos_score'])
fig.savefig('results/comparison.png')
```

---

## Error Handling

All API functions raise specific exceptions:

- `ModelNotFoundError`: Model file not found
- `ConfigurationError`: Invalid configuration
- `PredictionError`: Model prediction failed
- `TrainingError`: Training failed

Example:
```python
from src.exceptions import ModelNotFoundError

try: 
    model = UPFModel.load('invalid_path.pkl')
except ModelNotFoundError as e:
    logger.error(f"Failed to load model: {e}")
```

---

**Last Updated**:  January 2026