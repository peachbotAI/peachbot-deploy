import math


class SignalGenerator:
    def __init__(self, config):
        signal_cfg = config["SIGNAL"]

        self.mode = signal_cfg["mode"]
        self.base = float(signal_cfg["base"])
        self.amp = float(signal_cfg["amplitude"])
        self.freq = float(signal_cfg["frequency"])
        self.noise = float(signal_cfg["noise"])

        self.tick = 0  # deterministic counter

    def next(self, node_index: int) -> float:
        self.tick += 1

        t = self.tick * self.freq

        if self.mode == "stable":
            value = self.base

        elif self.mode == "noisy":
            value = self.base + (math.sin(t) * self.noise)

        elif self.mode == "spike":
            value = self.base + (math.sin(t) * self.amp)
            if self.tick % 20 == 0:
                value += self.amp * 2  # spike

        elif self.mode == "drift":
            value = self.base + (self.tick * 0.01)

        else:
            raise ValueError(f"Unknown SIGNAL mode: {self.mode}")

        # slight per-node variation (deterministic)
        value += node_index * 0.1

        return round(value, 2)