from models import Stage


STAGE_SEQUENCE = [
    Stage.A_WORK,
    Stage.A_PACKET,
    Stage.B_WORK,
    Stage.B_PACKET,
    Stage.C_WORK,
    Stage.C_PACKET,
    Stage.VALIDATE,
]


SAFE_CHECKPOINT_STAGES = {
    Stage.A_PACKET,
    Stage.B_PACKET,
    Stage.C_PACKET,
    Stage.VALIDATE,
}


def is_work_stage(stage: Stage) -> bool:
    return stage in {
        Stage.A_WORK,
        Stage.B_WORK,
        Stage.C_WORK,
    }


def is_packet_stage(stage: Stage) -> bool:
    return stage in {
        Stage.A_PACKET,
        Stage.B_PACKET,
        Stage.C_PACKET,
    }


def is_validation_stage(stage: Stage) -> bool:
    return stage == Stage.VALIDATE


def is_safe_checkpoint(stage: Stage) -> bool:
    return stage in SAFE_CHECKPOINT_STAGES


def get_next_stage(current_stage: Stage) -> Stage:
    current_index = STAGE_SEQUENCE.index(current_stage)
    next_index = (current_index + 1) % len(STAGE_SEQUENCE)
    return STAGE_SEQUENCE[next_index]


def get_node_slot_for_stage(stage: Stage) -> int | None:
    if stage in {Stage.A_WORK, Stage.A_PACKET}:
        return 0
    if stage in {Stage.B_WORK, Stage.B_PACKET}:
        return 1
    if stage in {Stage.C_WORK, Stage.C_PACKET}:
        return 2
    return None


def get_stage_group_name(stage: Stage) -> str:
    if is_work_stage(stage):
        return "work"
    if is_packet_stage(stage):
        return "packet"
    if is_validation_stage(stage):
        return "validate"
    if stage == Stage.PAUSED:
        return "paused"
    if stage == Stage.READY_FOR_NEXT_CYCLE:
        return "ready"
    return "unknown"


def describe_stage(stage: Stage) -> str:
    if stage == Stage.A_WORK:
        return "Agent A is in work mode."
    if stage == Stage.A_PACKET:
        return "Agent A is emitting a packet."
    if stage == Stage.B_WORK:
        return "Agent B is in work mode."
    if stage == Stage.B_PACKET:
        return "Agent B is emitting a packet."
    if stage == Stage.C_WORK:
        return "Agent C is in work mode."
    if stage == Stage.C_PACKET:
        return "Agent C is emitting a packet."
    if stage == Stage.VALIDATE:
        return "The triad is being validated."
    if stage == Stage.PAUSED:
        return "The system is paused."
    if stage == Stage.READY_FOR_NEXT_CYCLE:
        return "The system is ready for the next cycle."
    return "Unknown stage."