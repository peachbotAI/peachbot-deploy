import os


def load_env(env_path: str):
    config = {}

    with open(env_path) as f:
        for line in f:
            if "=" in line:
                k, v = line.strip().split("=")
                config[k] = v

    return config