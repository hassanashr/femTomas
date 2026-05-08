from dataclasses import dataclass, field

@dataclass
class Memory:
    """16-bit word-addressable memory."""
    data: dict[int, int] = field(default_factory=dict)

    def read(self, addr: int) -> int:
        return self.data.get(addr & 0xFFFF, 0) & 0xFFFF

    def write(self, addr: int, value: int):
        self.data[addr & 0xFFFF] = value & 0xFFFF
