# Changelog

All notable changes to **PeachBot Deploy** will be documented in this file.

This project adheres to:
- Deterministic architecture principles
- Config-driven evolution
- Reproducible system behavior

---

## [0.3.0] — Deterministic Simulation Engine (Latest)

### Added
- Deterministic **Signal Engine**
  - Tick-based signal generation
  - Config-driven modes: `stable`, `noisy`, `spike`, `drift`
- Config-driven **Node System**
  - Nodes defined entirely via YAML
  - Per-node threshold configuration
- Structured **Event System**
  - Timeline now stores:
    - node
    - value
    - severity
    - timestamp
- **Severity Classification Layer**
  - Multi-level: `OK`, `LOW`, `MEDIUM`, `HIGH`
  - Fully configurable thresholds
- Enhanced **System Dashboard**
  - RAM (total + available)
  - Node count
  - Refresh rate
  - Severity thresholds visibility

### Changed
- Replaced non-deterministic `time.time()` signal generation
- Migrated from global `THRESHOLDS` → per-node config (`NODES`)
- Timeline upgraded from string logs → structured events
- System behavior now strictly config-driven

### Removed
- Implicit defaults and hidden fallbacks
- Hardcoded node definitions (`ALPHA`, `BRAVO`, `CHARLIE`)
- Non-deterministic signal sources

### Fixed
- Timeline panel crash due to schema mismatch
- Node initialization order (`self.nodes` before use)
- Threshold inconsistencies across nodes

---

## [0.2.0] — Observability & Intelligence Layer

### Added
- Live dashboard (HTOP-style UI)
- Signal trend visualization (history buffers)
- Anomaly detection system
- Timeline panel for anomaly tracking
- Logging system:
  - runtime logs
  - anomaly logs
- Replay system:
  - deterministic playback from logs

### Changed
- Improved UI layout stability
- Enhanced anomaly detection logic

### Fixed
- Dashboard rendering issues
- Logging inconsistencies

---

## [0.1.0] — Initial Control Plane

### Added
- Core system orchestrator
- Execution pipeline:
  - KG → Core → FILA → Edge
- Placeholder modules for:
  - FILA
  - Edge
  - Core
- Environment configuration support
- Basic CLI execution

---

## Versioning Strategy

Format:

- **MAJOR** → Architectural shift
- **MINOR** → New capabilities (e.g., signal engine)
- **PATCH** → Fixes / refinements

---

## Philosophy

Every version must:

- Be deterministic
- Be reproducible
- Be config-driven
- Avoid hidden logic

---

## Author

**Swapin Vidya**  
PeachBot Research & Innovation
