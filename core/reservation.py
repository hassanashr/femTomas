from dataclasses import dataclass
from typing import Optional
from core.functional_units import FUType

@dataclass
class RSEntry:
    name:      str
    fu_type:   FUType
    busy:      bool  = False
    op:        Optional[str] = None # String to avoid Circular Import

    vj:        Optional[int] = None
    vk:        Optional[int] = None

    qj:        Optional[str] = None
    qk:        Optional[str] = None

    dest_reg:  Optional[int] = None
    imm:       Optional[int] = None
    addr:      Optional[int] = None

    store_val: Optional[int] = None
    store_tag: Optional[str] = None

    exec_cycles_remaining: int = 0
    exec_cycles_total:     int = 0

    instr_index: Optional[int] = None
    result: Optional[int] = None 
