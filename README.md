# PeachBot Deploy

![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)
![Version](https://img.shields.io/badge/version-0.3.0-green.svg)
![Version](https://img.shields.io/badge/version-0.3.0-green.svg)
![Architecture](https://img.shields.io/badge/design-deterministic-orange.svg)
![Execution](https://img.shields.io/badge/runtime-edge--native-purple.svg)
![Simulation](https://img.shields.io/badge/simulation-deterministic-blue.svg)


> **The Control Plane for Edge Intelligence.** \> PeachBot Deploy is the high-performance orchestration layer designed to execute deterministic distributed intelligence across localized hardware.

-----

## Strategic Overview

**PeachBot Deploy** standardizes how decentralized intelligence is initialized, sequenced, and monitored. It serves as the bridge between raw signal processing and edge-native decision making, ensuring that the **PeachBot Ecosystem** remains reproducible, hardware-aware, and entirely cloud-independent.

### The Stack Components:

  * **Knowledge Graphs (KG)**: High-density semantic priors for context-aware reasoning.
  * **Core (SBC)**: The primary Signal Processing & Reasoning Engine.
  * **FILA**: Federated Intelligence Layer for cross-node synchronization.
  * **Edge**: The low-latency execution layer for final deterministic action.

-----

## Why PeachBot Deploy?

In the realm of Edge AI, orchestration is often the weakest link. **PeachBot Deploy** solves this by enforcing a strict **Control Plane** architecture.

### Core Value Propositions

  * **Deterministic Orchestration**: Eliminates non-deterministic drift. Every cycle is reproducible, ensuring "Same Input → Same Intelligence → Same Action."
  * **Hardware-Aware Execution**: Automatically detects and scales profiles for x86\_64, ARM, and specialized SBC architectures (Jetson/Pi).
  * **Control Plane Visibility**: Replaces opaque logs with a high-fidelity, real-time telemetry dashboard.
  * **Zero-Cloud Sovereignty**: Designed for air-gapped environments where data privacy and low latency are non-negotiable.

-----

## System Architecture

```mermaid
graph TD
    %% Global Styling
    classDef orchestrator fill:#f96,stroke:#333,stroke-width:2px,color:#fff;
    classDef logic fill:#bbf,stroke:#333,stroke-width:1px;
    classDef execution fill:#dfd,stroke:#333,stroke-width:2px;
    classDef data fill:#eee,stroke:#333,stroke-dasharray: 5 5;

    subgraph Control_Plane [PeachBot Deploy Orchestrator]
        System[System Initialization]
        Config[Environment Config]
        Dash[Live Dashboard / Monitoring]
    end

    subgraph Intelligence_Layers [Distributed Intelligence]
        KG[(Knowledge Graphs)]
        Core[SBC Reasoning Engine]
        FILA[Federated Intelligence Layer]
    end

    subgraph Runtime [Execution Layer]
        Edge[Edge Native Runner]
    end

    %% Flow
    System --> Config
    Config --> KG
    KG -->|Semantic Priors| Core
    Core -->|Local Reasoning| FILA
    FILA -->|Federated Context| Edge
    
    %% Monitoring Feedback
    Edge -.->|Telemetry| Dash
    Core -.->|Signal Status| Dash
    
    %% Applying Styles
    class System,Config,Dash orchestrator;
    class Core,FILA logic;
    class Edge execution;
    class KG data;
```

-----

## Mission-Critical Features

  * **Cinematic Boot Engine**: Cold-start sequence featuring hardware profiling and neural core synchronization.
  * **Live Dashboard (HTOP-Style)**: A high-density terminal interface for monitoring signal trends and node-level health.
  * **Anomaly Mitigation**: Automated visual triggers and thresholding for real-time anomaly detection.
  * **Unified Environment**: Standardized configuration management for seamless cross-platform deployment (Windows/Linux).

-----

## Deterministic Signal Engine (v0.3)

PeachBot Deploy now includes a fully **config-driven signal generation engine**, replacing all non-deterministic runtime behavior.

### Key Properties

- Deterministic (tick-based, reproducible)
- Configurable signal modes
- Node-aware signal variation
- Research-grade simulation fidelity

### Supported Modes

- **stable** → constant signals  
- **noisy** → bounded oscillations  
- **spike** → controlled anomaly injection  
- **drift** → gradual deviation over time  

### Configuration Example

```yaml
SIGNAL:
  mode: spike
  base: 1.0
  amplitude: 0.5
  frequency: 0.2
  noise: 0.1
  ```


## Installation & Initialization

### 1. Setup Environment

#### Windows

```bash
scripts\start.bat
```

#### Linux / macOS

```bash
chmod +x scripts/setup.sh
chmod +x scripts/start.sh

./scripts/setup.sh
./scripts/start.sh
```

---

### 2. What These Scripts Do

**setup.sh**

* Creates Python virtual environment
* Installs dependencies
* Installs PeachBot in editable mode

**start.sh / start.bat**

* Activates virtual environment
* Launches PeachBot system

---

### 3. Optional: Manual Setup (Advanced Users)

```bash
# Create virtual environment
python -m venv venv

# Activate
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run
python -m launcher.system
```


-----

## Operational Insights

When the system initializes, the orchestrator performs a three-stage sequence:

1.  **Hardware Profiling**: Real-time analysis of OS, Architecture, and Processor cycles.
2.  **Telemetry Stream**: Live signal ingestion through the SBC Reasoning Engine.
3.  **Edge Execution**: Final deterministic outputs rendered via the Live Terminal Dashboard.

-----

## Design Philosophy

  * **Data Sovereignty**: Strictly protocol-driven; no raw data leakage between layers.
  * **Config-Driven**: No hardcoded behavior. All system dynamics originate from structured configuration.
  * **Hardware-First**: Logic adapts to the physical constraints of the edge device, not vice versa.
  * **Deterministic Only**: Every decision path is traceable and verifiable.
  * **Visibility**: If it isn't monitored, it isn't running.

-----

## License & Ethics

Licensed under the **Apache License 2.0**.  
PeachBot Deploy is a tool for deterministic research and innovation.

## Author

**Swapin Vidya** *Lead Architect — PeachBot Research & Innovation*

-----

## Version

**v0.3.0 — Deterministic Simulation Complete**

- Config-driven nodes
- Structured anomaly system
- Severity-based intelligence
- Deterministic signal engine

-----

