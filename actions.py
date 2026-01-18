from enum import Enum

class Action(Enum):
    IDENTITY = "IDENTITY"
    SWAP_01 = "SWAP_01"
    SWAP_12 = "SWAP_12"
    SWAP_02 = "SWAP_02"
    ROTATE_LEFT = "ROTATE_LEFT"
    ROTATE_RIGHT = "ROTATE_RIGHT"
    SPECIAL_A = "SPECIAL_A"
    SPECIAL_B = "SPECIAL_B"
    SPECIAL_C = "SPECIAL_C"