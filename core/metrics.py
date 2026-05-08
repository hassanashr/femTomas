from dataclasses import dataclass

@dataclass
class Metrics:
    branch_count: int = 0
    mispredictions: int = 0
    instructions_completed: int = 0
