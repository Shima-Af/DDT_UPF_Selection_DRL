# Data Flow Documentation

## Overview

This document details how data flows through the UPF Digital Twin system, from traffic input to visualization output.

## Data Types

### Traffic Data
```python
{
    'timestamp': datetime,
    'traffic_mbps': float,      # Traffic load in Mbps
    'source':  str,               # 'real-time', 'simulated', 'replay'
    'metadata': dict            # Additional context
}
```

### State Vector
```python
state = np.array([
    traffic_current,           # [0] Current traffic (normalized)
    traffic_t1,                # [1] Traffic at t-1
    traffic_t2,                # [2] Traffic at t-2
    traffic_t3,                # [3] Traffic at t-3
    traffic_t4,                # [4] Traffic at t-4
    current_upf,               # [5] 0=UPF-A, 1=UPF-B
    power_normalized,          # [6] Current power (normalized)
    qos_current,               # [7] Current QoS [0-1]
    time_since_switch,         # [8] Steps since switch (normalized)
    time_of_day                # [9] Hour/24
])
# Shape: (10,)
```

### Action
```python
action = 0  # UPF-A
# or
action = 1  # UPF-B
```

### Metrics
```python
{
    'timestamp': datetime,
    'timestep': int,
    'traffic_mbps': float,
    'selected_upf': str,
    'power_kw': float,
    'qos_score': float,
    'reward':  float,
    'switched': bool,
    'cumulative_power': float,
    'cumulative_switches': int
}
```

## Step-by-Step Flow

### 1. Traffic Ingestion

```python
# src/data/traffic_generator.py
class TrafficGenerator:
    def get_traffic(self, timestep: int) -> float:
        """
        Returns traffic load at given timestep.
        
        Sources:
        - Real-time:  Query from API/database
        - Simulated:  Generate from model (Poisson, seasonal, etc.)
        - Replay: Read from historical trace file
        """
```

**Example**:
```python
traffic_gen = TrafficGenerator(source='simulated', pattern='daily')
traffic = traffic_gen. get_traffic(t=100)
# Returns:  450. 5 Mbps
```

### 2. State Construction

```python
# src/digital_twin/state_manager.py
class StateManager:
    def build_state(self, traffic: float) -> np.ndarray:
        """
        Constructs state vector from current and historical data.
        """
        # Normalize traffic (0-1000 Mbps → 0-1)
        norm_traffic = traffic / 1000.0
        
        # Get history
        traffic_history = self.get_traffic_history(window=4)
        
        # Build state
        state = np.array([
            norm_traffic,
            *traffic_history,
            float(self.current_upf == 'UPF-B'),
            self.normalize_power(self.current_power),
            self.current_qos,
            self. steps_since_switch / 100.0,
            self.get_time_of_day()
        ])
        
        return state
```

**Example State**:
```python
state = [0.45,  # Current traffic:  450 Mbps
         0.42,  # t-1: 420 Mbps
         0.38,  # t-2: 380 Mbps
         0.40,  # t-3: 400 Mbps
         0.35,  # t-4: 350 Mbps
         1.0,   # Current UPF: UPF-B
         0.64,  # Power: 3.2 kW (normalized)
         0.89,  # QoS: 0.89
         0.45,  # 45 steps since switch
         0.625] # Time:  15: 00 (15/24)
```

### 3. RL Decision

```python
# src/rl/agent.py
class RLAgent:
    def select_action(self, state: np.ndarray, 
                     training: bool = False) -> int:
        """
        Selects action using policy network.
        
        Training mode: Explores with epsilon-greedy or stochastic policy
        Inference mode:  Deterministic policy (greedy)
        """
        if training and np.random.rand() < self.epsilon:
            return np. random.randint(0, 2)  # Explore
        
        # Policy network forward pass
        with torch.no_grad():
            state_tensor = torch.FloatTensor(state)
            action_probs = self.policy_network(state_tensor)
            action = torch.argmax(action_probs).item()
        
        return action
```

**Example**:
```python
agent = RLAgent. load('models/ppo_agent.pkl')
action = agent.select_action(state)
# Returns: 1 (Select UPF-B)
```

### 4. Surrogate Model Prediction

```python
# src/models/upf_a_model. py
class UPFAModel:
    def predict_power(self, traffic: float) -> float:
        """
        Predicts power consumption for UPF-A.
        
        Model types:
        - Linear regression
        - Polynomial regression
        - Neural network
        - Ensemble
        """
        # Example:  Quadratic model
        power = self.coeffs[0] + \
                self.coeffs[1] * traffic + \
                self.coeffs[2] * traffic**2
        return max(power, self.idle_power)
    
    def predict_qos(self, traffic: float) -> float:
        """
        Predicts QoS score for UPF-A.
        
        Returns value in [0, 1] where:
        - 1. 0 = Perfect QoS
        - 0.0 = Unacceptable QoS
        """
        # Example: Logistic function
        if traffic < self.capacity:
            return 1.0
        else:
            overflow = traffic - self.capacity
            qos = 1.0 / (1.0 + np. exp(self.decay_rate * overflow))
            return qos
```

**Example**:
```python
upf_a = UPFAModel. load('models/upf_a. pkl')
power = upf_a.predict_power(traffic=450.5)  # Returns:  3.2 kW
qos = upf_a.predict_qos(traffic=450.5)      # Returns: 0.89
```

### 5. Reward Calculation

```python
# src/rl/reward_function.py
class RewardFunction:
    def __init__(self, alpha=1.0, beta=0.5, gamma=0.1):
        self.alpha = alpha  # QoS weight
        self.beta = beta    # Power weight
        self.gamma = gamma  # Switch penalty
    
    def calculate(self, qos: float, power: float, 
                  switched: bool) -> float:
        """
        Calculates reward for current state-action. 
        
        Formula:  r = α·QoS - β·(Power/P_max) - γ·switch_indicator
        """
        # Normalize power (assume max = 5 kW)
        norm_power = power / 5.0
        
        # Calculate reward
        reward = self.alpha * qos - self.beta * norm_power
        
        # Penalize switching
        if switched:
            reward -= self.gamma
        
        return reward
```

**Example**:
```python
reward_fn = RewardFunction(alpha=1.0, beta=0.5, gamma=0.1)
reward = reward_fn.calculate(qos=0.89, power=3.2, switched=False)
# Returns: 0.89 - 0.5*(3.2/5.0) - 0 = 0.57
```

### 6. State Update

```python
# src/digital_twin/state_manager. py
class StateManager:
    def update(self, action: int, power: float, qos:  float):
        """
        Updates internal state after action execution.
        """
        # Update UPF selection
        new_upf = 'UPF-A' if action == 0 else 'UPF-B'
        switched = (new_upf != self.current_upf)
        self.current_upf = new_upf
        
        # Update metrics
        self.current_power = power
        self. current_qos = qos
        
        # Update switch counter
        if switched:
            self.total_switches += 1
            self.steps_since_switch = 0
        else:
            self.steps_since_switch += 1
        
        # Update history buffers
        self.power_history.append(power)
        self.qos_history. append(qos)
        
        # Notify observers
        self.notify_observers()
```

### 7. Metrics Logging

```python
# src/digital_twin/metrics_tracker.py
class MetricsTracker:
    def log(self, timestep: int, traffic:  float, action: int,
            power: float, qos: float, reward: float):
        """
        Logs metrics to storage backend.
        """
        entry = {
            'timestamp': datetime.now(),
            'timestep': timestep,
            'traffic_mbps': traffic,
            'selected_upf': 'UPF-A' if action == 0 else 'UPF-B',
            'power_kw': power,
            'qos_score':  qos,
            'reward':  reward,
            'switched': action != self.previous_action,
            'cumulative_power': self.cumulative_power,
            'cumulative_switches': self.cumulative_switches
        }
        
        # Write to database/file
        self.storage.write(entry)
        
        # Update cumulative metrics
        self.cumulative_power += power * self.dt
        if entry['switched']:
            self.cumulative_switches += 1
        
        self.previous_action = action
```

### 8. Visualization Update

```python
# src/visualization/dashboard.py
class Dashboard:
    def update(self, metrics: dict):
        """
        Updates dashboard with latest metrics.
        """
        # Update traffic plot
        self.traffic_plot. add_point(
            x=metrics['timestamp'],
            y=metrics['traffic_mbps']
        )
        
        # Update UPF indicator
        self.upf_indicator.set_value(metrics['selected_upf'])
        
        # Update gauges
        self.power_gauge.set_value(metrics['power_kw'])
        self.qos_gauge.set_value(metrics['qos_score'])
        self.reward_gauge.set_value(metrics['reward'])
        
        # Update cumulative metrics
        self.cumulative_panel.update({
            'total_energy': metrics['cumulative_power'],
            'total_switches': metrics['cumulative_switches'],
            'avg_qos': np.mean(self.qos_history)
        })
        
        # Refresh display
        self.refresh()
```

## Data Storage

### Time-Series Data
```python
# Using InfluxDB or similar
measurement = "upf_metrics"
fields = {
    "traffic_mbps": float,
    "power_kw": float,
    "qos_score": float,
    "reward": float
}
tags = {
    "upf_type": str,
    "experiment_id": str
}
```

### Model Checkpoints
```
models/
├── upf_a_power.pkl          # Surrogate model weights
├── upf_a_qos.pkl
├── upf_b_power.pkl
├── upf_b_qos.pkl
└── rl_agent/
    ├── policy_network.pth    # Policy network weights
    ├── value_network.pth     # Value network weights (if applicable)
    └── checkpoint_metadata.json
```

### Experiment Results
```
data/results/
└── experiment_20260115_143022/
    ├── config.yaml           # Experiment configuration
    ├── metrics.csv           # Time-series metrics
    ├── summary.json          # Aggregate statistics
    └── plots/
        ├── traffic. png
        ├── power_comparison.png
        └── qos_comparison.png
```

## Data Validation

### Input Validation
```python
def validate_traffic(traffic: float) -> float:
    """Ensures traffic is within valid range."""
    if traffic < 0:
        logger.warning(f"Negative traffic: {traffic}, setting to 0")
        return 0.0
    if traffic > 10000:  # 10 Gbps max
        logger.warning(f"Traffic exceeds max: {traffic}")
        return 10000.0
    return traffic
```

### Output Validation
```python
def validate_metrics(power: float, qos: float) -> tuple:
    """Ensures predictions are physically valid."""
    # Power must be positive
    power = max(power, 0.0)
    
    # QoS must be in [0, 1]
    qos = np.clip(qos, 0.0, 1.0)
    
    return power, qos
```

## Performance Optimization

### Batching
```python
# Predict for multiple timesteps at once
traffics = np.array([450, 460, 470, 480])
powers = upf_a_model.predict_power_batch(traffics)
qoss = upf_a_model.predict_qos_batch(traffics)
```

### Caching
```python
from functools import lru_cache

@lru_cache(maxsize=1000)
def get_prediction(upf_type: str, traffic:  int) -> tuple:
    """Cache predictions for identical inputs."""
    # Round traffic to nearest 10 Mbps for caching
    traffic_rounded = round(traffic, -1)
    return model.predict(traffic_rounded)
```

---

**Last Updated**: January 2026