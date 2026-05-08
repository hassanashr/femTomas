from dataclasses import dataclass, field
from typing import Optional

@dataclass
class RegisterFile:
    values: list[int] = field(default_factory=lambda: [0] * 8)
    qi:     list[Optional[str]] = field(default_factory=lambda: [None] * 8)

    def read(self, reg: int) -> tuple[Optional[int], Optional[str]]:
        """Return (value, tag). If qi[reg] is set, value is None."""
        if self.qi[reg] is not None:
            return None, self.qi[reg]
        return self.values[reg] & 0xFFFF, None

    def write(self, reg: int, value: int, from_rs: str) -> bool:
        """
        Write value to register only if qi[reg] == from_rs.
        Returns True if the write was committed, False if it was superseded.
        """
        if reg == 0:
            return False   # R0 is hardwired to 0
        if self.qi[reg] == from_rs:
            self.values[reg] = value & 0xFFFF
            self.qi[reg] = None
            return True
        return False
