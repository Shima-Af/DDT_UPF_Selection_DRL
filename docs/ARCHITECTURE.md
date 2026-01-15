# Architecture Documentation

## Table of Contents
1. [Overview](#overview)
2. [System Layers](#system-layers)
3. [Component Details](#component-details)
4. [Data Flow](#data-flow)
5. [Runtime Execution](#runtime-execution)

## Overview

The UPF Digital Twin is built on a three-layer architecture:

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           VISUALIZATION LAYER                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌─────────────┐│
│  │  Live View   │  │  Historical  │  │   Metrics    │  │  Control    ││
│  │  Dashboard   │  │   Analysis   │  │   Dashboard  │  │   Panel     ││
│  └──────────────┘  └──────────────┘  └──────────────┘  └─────────────┘│
└────────────────────────────────────┬────────────────────────────────────┘
                                     │
┌────────────────────────────────────┴────────────────────────────────────┐
│                          APPLICATION LAYER                               │
│  ┌───────────────────────────────────────────────────────────────────┐ │
│  │                     RL DECISION ENGINE                             │ │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐   │ │
│  │  │ RL Algorithm │  │    Policy    │  │  Reward Calculator   │   │ │
│  │  │  (PPO/DQN/   │  │   Network    │  │                      │   │ │
│  │  │    SAC)      │  │              │  │  α·QoS - β·Power     │   │ │
│  │  └──────────────┘  └──────────────┘  └──────────────────────┘   │ │
│  └───────────────────────────────────────────────────────────────────┘ │
│                                     │                                    │
│  ┌────────────────────────────────┴─────────────────────────────────┐ │
│  │                    DIGITAL TWIN CORE                              │ │
│  │  ┌────────────────────────────────────────────────────────────┐  │ │
│  │  │            STATE MANAGER & ORCHESTRATOR                     │  │ │
│  │  │  • Current UPF state   • Traffic buffer  • Metrics tracker │  │ │
│  │  └────────────────────────────────────────────────────────────┘  │ │
│  │                                                                    │ │
│  │  ┌──────────────────────┐      ┌──────────────────────┐         │ │
│  │  │  UPF-A SURROGATE     │      │  UPF-B SURROGATE     │         │ │
│  │  │  ┌────────────────┐  │      │  ┌────────────────┐  │         │ │
│  │  │  │ Power Model    │  │      │  │ Power Model    │  │         │ │
│  │  │  │ f(traffic)→kW  │  │      │  │ f(traffic)→kW  │  │         │ │
│  │  │  └────────────────┘  │      │  └────────────────┘  │         │ │
│  │  │  ┌────────────────┐  │      │  ┌────────────────┐  │         │ │
│  │  │  │  QoS Model     │  │      │  │  QoS Model     │  │         │ │
│  │  │  │ f(traffic)→score│ │      ��  │ f(traffic)→score│ │         │ │
│  │  │  └────────────────┘  │      │  └────────────────┘  │         │ │
│  │  └──────────────────────┘      └──────────────────────┘         │ │
│  └────────────────────────────────────────────────────────────────────┘│
└────────────────────────────────────┬────────────────────────────────────┘
                                     │
┌────────────────────────────────────┴────────────────────────────────────┐
│                            DATA LAYER                                    │
│  ┌──────────────────┐  ┌──────────────────┐  ┌────────────────────┐   │
│  │  Traffic Source  │  │  Training Data   │  │  Metrics Storage   │   │
│  │  • Real-time     │  │  • Historical    │  │  • Time-series DB  │   │
│  │  • Simulated     │  │    traces        │  │  • Results cache   │   │
│  │  • Replay        │  │  • Replay buffer │  │                    │   │
│  └──────────────────┘  └──────────────────┘  └────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────┘
```

## System Layers

### 1. Data Layer
**Purpose**: Manages all data input/output operations

**Components**:
- **Traffic Source**: Generates or streams traffic data
  - Real-time:  Connects to live data streams
  - Simulated:  Synthetic traffic generation
  - Replay: Historical trace playback
  
- **Training Data**: Stores historical data for model training
  - Traffic traces (CSV, Parquet)
  - Labeled power/QoS measurements
  - Replay buffers for RL training

- **Metrics Storage**: Persists simulation results
  - Time-series database (e.g., InfluxDB)
  - Results cache for dashboard queries

**Key Classes**:
```python
src/data/traffic_generator.py
src/data/data_loader.py
src/data/preprocessor.py
```

### 2. Application Layer

#### Digital Twin Core
**Purpose**: Orchestrates simulation and maintains system state

**Components**:
- **State Manager**: Tracks current system state
  ```python
  class StateManager: 
      - current_upf:  str
      - traffic_history: deque
      - power_history: deque
      - qos_history: deque
      - switch_count: int
  ```

- **Surrogate Models**: Predict UPF behavior
  - **UPF-A Models**: Power & QoS for UPF type A
  - **UPF-B Models**: Power & QoS for UPF type B
  
  ```python
  class SurrogateModel:
      def predict_power(traffic:  float) -> float
      def predict_qos(traffic: float) -> float
  ```

- **Simulator**: Executes time-step simulation
  ```python
  class Simulator: 
      def step(action, traffic) -> metrics
      def reset() -> initial_state
  ```

**Key Classes**:
```python
src/digital_twin/twin_core.py
src/digital_twin/state_manager.py
src/digital_twin/simulator.py
src/models/upf_a_model.py
src/models/upf_b_model. py
```

#### RL Decision Engine
**Purpose**: Makes intelligent UPF selection decisions

**Components**:
- **RL Algorithm**: Policy learning (PPO, DQN, SAC)
- **Policy Network**: Neural network for decision-making
- **Reward Calculator**:  Evaluates action quality

**State Space**:
```python
state = {
    'traffic_current': float,      # Current traffic (Mbps)
    'traffic_history': np.array,   # Last N timesteps
    'current_upf': int,             # 0=UPF-A, 1=UPF-B
    'power_current': float,         # Current power (kW)
    'qos_current': float,           # Current QoS [0-1]
    'time_since_switch': int,       # Steps since last switch
    'time_of_day': float           # Normalized [0-1]
}
```

**Action Space**:
```python
action = {
    0: 'SELECT_UPF_A',
    1: 'SELECT_UPF_B'
}
```

**Reward Function**:
```python
reward = α * qos - β * normalized_power - γ * switching_penalty

where:
  α = QoS weight (e.g., 1.0)
  β = Power weight (e.g., 0.5)
  γ = Switch penalty (e.g., 0.1)
```

**Key Classes**:
```python
src/rl/environment.py
src/rl/agent.py
src/rl/reward_function.py
src/rl/policies/ppo_policy.py
```

### 3. Visualization Layer
**Purpose**: Provides user interface and analytics

**Components**:
- **Live View Dashboard**: Real-time monitoring
- **Historical Analysis**:  Retrospective analysis tools
- **Metrics Dashboard**: KPI visualization
- **Control Panel**:  Simulation control interface

**Key Classes**:
```python
src/visualization/dashboard. py
src/visualization/live_view.py
src/visualization/plots.py
```

## Data Flow

### Complete Data Flow Diagram

```
    [Traffic Source]
           │
           │ Traffic Load (t) in Mbps
           ▼
    ┌─────────────┐
    │   State     │
    │  Aggregator │◀───── Previous State
    └─────────────┘
           │
           │ State Vector:  [traffic(t), traffic(t-1:t-n), 
           │                current_upf, power, qos, time]
           ▼
    ┌─────────────────┐
    │   RL Agent      │
    │  Policy(state)  │
    └─────────────────┘
           │
           │ Action:  [Select UPF-A] or [Select UPF-B]
           ▼
    ┌─────────────────────────────────────┐
    │    Digital Twin Simulator           │
    │                                     │
    │    IF Action == UPF-A:                │
    │    ├─► UPF-A Power Model → Power_A  │
    │    └─► UPF-A QoS Model → QoS_A     │
    │                                     │
    │    IF Action == UPF-B:               │
    │    ├─► UPF-B Power Model → Power_B  │
    │    └─► UPF-B QoS Model → QoS_B     │
    └─────────────────────────────────────┘
           │
           │ Predictions: Power, QoS
           ▼
    ┌─────────────────┐
    │ Reward Function │
    │ r = α·QoS -     │
    │     β·Power -   │
    │     γ·switch    │
    └─────────────────┘
           │
           │ Reward Signal
           ├────────────────────────┐
           │                        │
           ▼                        ▼
    ┌─────────────┐         ┌─────────────┐
    │ RL Training │         │ Metrics     │
    │  (update)   │         │  Logger     │
    └─────────────┘         └─────────────┘
                                   │
                                   ▼
                            ┌─────────────┐
                            │ Visualization│
                            │  Dashboard  │
                            └─────────────┘
```

### Sequence Diagram

```
Traffic    State     RL       Digital     Surrogate   Dashboard
Source     Manager   Agent    Twin Core   Models      
  │          │        │          │            │           │
  │──traffic→│        │          │            │           │
  │          │        │          │            │           │
  │          │─state→ │          │            │           │
  │          │        │          │            │           │
  │          │        │─action→  │            │           │
  │          │        │          │            │           │
  │          │        │          │──predict→  │           │
  │          │        │          │            │           │
  │          │        │          │←─results── │           │
  │          │        │          │            │           │
  │          │        │ ←reward──│            │           │
  │          │        │          │            │           │
  │          │ ←update─────────  │            │           │
  │          │        │          │            │           │
  │          │        │          │            │           │
  │          │─────metrics──────────────────────────────→ │
  │          │        │          │            │           │
  │          │        │          │            │           │  [Display]
  │          │        │          │            │           │
 (repeat for next timestep)
```

## Runtime Execution

### Initialization Phase

```
┌──────────────────────────────────────────────────────────────┐
│                    INITIALIZATION PHASE                       │
├──────────────────────────────────────────────────────────────┤
│ 1. Load Configuration (config.yaml)                          │
│ 2. Initialize Surrogate Models (UPF-A, UPF-B)               │
│    - Load pre-trained weights                                │
│    - Validate model inputs/outputs                           │
│ 3. Load Pre-trained RL Agent (or create new)                │
│    - Load policy network weights                             │
│    - Initialize experience replay buffer                     │
│ 4. Setup Traffic Source (real-time/simulation)              │
│    - Connect to data stream OR load traces                   │
│ 5. Initialize State Manager                                  │
│    - Reset state vectors                                     │
│    - Clear history buffers                                   │
│ 6. Launch Dashboard (if visualization enabled)               │
│    - Start Streamlit/Dash server                            │
│    - Initialize plot components                              │
└──────────────────────────────────────────────────────────────┘
```

### Main Execution Loop

```python
for t in range(total_timesteps):
    # Step 1: Get traffic at time t
    traffic_load = traffic_source.get(t)
    
    # Step 2: Build state vector
    state = state_manager.build_state(
        traffic=traffic_load,
        current_upf=current_upf,
        history=traffic_history
    )
    
    # Step 3: RL agent decides action
    action = rl_agent.select_action(state)
    
    # Step 4: Query surrogate models
    if action == UPF_A: 
        power = upf_a_model.predict_power(traffic_load)
        qos = upf_a_model.predict_qos(traffic_load)
    else:
        power = upf_b_model.predict_power(traffic_load)
        qos = upf_b_model.predict_qos(traffic_load)
    
    # Step 5: Calculate reward
    switched = (action != previous_action)
    reward = reward_function.calculate(qos, power, switched)
    
    # Step 6: Update state & log metrics
    state_manager.update(action, power, qos)
    metrics_logger.log(t, traffic_load, action, power, qos, reward)
    
    # Step 7: Update visualization
    if dashboard_enabled:
        dashboard.update(current_metrics)
    
    # Step 8: RL agent learning (if training mode)
    if training_mode: 
        rl_agent.store_transition(state, action, reward, next_state)
        if t % update_frequency == 0:
            rl_agent.train()
    
    # Update previous action
    previous_action = action
```

## Key Design Patterns

### 1. Strategy Pattern
Different RL algorithms (PPO, DQN, SAC) implement same interface:
```python
class RLAgent(ABC):
    @abstractmethod
    def select_action(self, state) -> int
    
    @abstractmethod
    def train(self) -> dict
```

### 2. Observer Pattern
Dashboard subscribes to state changes:
```python
state_manager.attach(dashboard_observer)
```

### 3. Factory Pattern
Create models dynamically:
```python
model_factory. create('upf_a', model_type='power')
```

## Performance Considerations

### 1. Model Inference
- Surrogate models: < 1ms inference time
- Use batch prediction for multiple UPFs
- Cache predictions for identical inputs

### 2. State Management
- Use fixed-size circular buffers for history
- Limit state vector dimensionality
- Efficient numpy operations

### 3. Visualization
- Update dashboard at reduced frequency (e.g., 1 Hz)
- Use downsampling for historical plots
- Implement progressive rendering

## Scalability

### Horizontal Scaling
- Multiple parallel simulations with different seeds
- Distributed training using Ray/MPI
- Separate worker processes for each UPF model

### Vertical Scaling
- GPU acceleration for surrogate models (PyTorch/TensorFlow)
- Vectorized environments (Stable-Baselines3)
- Optimized data pipelines

## Security Considerations

- No sensitive data in configuration files
- API authentication for remote dashboards
- Validate all user inputs
- Secure model weight storage

---

**Last Updated**: January 2026
**Version**: 1.0