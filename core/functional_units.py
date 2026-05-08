from dataclasses import dataclass
from enum import Enum, auto

class FUType(Enum):
    LOAD     = auto()
    STORE    = auto()
    BEQ      = auto()
    CALL_RET = auto()
    ADD_SUB  = auto()
    AND      = auto()
    MUL      = auto()

@dataclass(frozen=True)
class FUConfig:
    fu_type:      FUType
    num_stations: int    # number of reservation stations (= number of FUs, 1-to-1)
    exec_cycles:  int    # total execution cycles

# Canonical hardware table (do not modify)
HW_CONFIG: dict[FUType, FUConfig] = {
    FUType.LOAD:     FUConfig(FUType.LOAD,     2,  8),   # 2 addr + 6 mem
    FUType.STORE:    FUConfig(FUType.STORE,    2,  8),   # 2 addr + 6 mem
    FUType.BEQ:      FUConfig(FUType.BEQ,      2,  1),
    FUType.CALL_RET: FUConfig(FUType.CALL_RET, 1,  1),
    FUType.ADD_SUB:  FUConfig(FUType.ADD_SUB,  4,  2),
    FUType.AND:      FUConfig(FUType.AND,       2,  1),
    FUType.MUL:      FUConfig(FUType.MUL,       1,  8),
}

def get_fu_type(opcode) -> FUType:
    """Map an opcode to its functional unit type."""
    from core.isa import Opcode
    mapping = {
        Opcode.LOAD:  FUType.LOAD,
        Opcode.STORE: FUType.STORE,
        Opcode.BEQ:   FUType.BEQ,
        Opcode.CALL:  FUType.CALL_RET,
        Opcode.RET:   FUType.CALL_RET,
        Opcode.ADD:   FUType.ADD_SUB,
        Opcode.SUB:   FUType.ADD_SUB,
        Opcode.AND:   FUType.AND,
        Opcode.MUL:   FUType.MUL,
    }
    return mapping[opcode]
