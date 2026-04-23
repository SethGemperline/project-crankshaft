from enum import Enum


class Stage(str, Enum):
    A_WORK = "A_WORK"
    A_PACKET = "A_PACKET"
    B_WORK = "B_WORK"
    B_PACKET = "B_PACKET"
    C_WORK = "C_WORK"
    C_PACKET = "C_PACKET"
    VALIDATE = "VALIDATE"
    PAUSED = "PAUSED"
    READY_FOR_NEXT_CYCLE = "READY_FOR_NEXT_CYCLE"