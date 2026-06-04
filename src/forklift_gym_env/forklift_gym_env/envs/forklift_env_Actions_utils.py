from gym import spaces
from forklift_gym_env.envs.utils import ActionType
import numpy as np


def action_space_factory(env, act_types):
    """
    Returns observation space that corresponds to obs_type
    Inputs:
        env (class ForkliftEnv): Reference to ForkliftEnv in which the agent will take the actions implemented here.
        act_type (List(ActionType)): specifies which actions can be taken by the agent.
    """
    for act_type in act_types:
        assert act_type in ActionType

    low = []
    high = []
    for act_type in act_types:
        if act_type == ActionType.DIFF_CONT:
            low.extend([-1.0, -1.0])
            high.extend([1.0, 1.0])
        elif act_type == ActionType.FORK_JOINT_CONT:
            low.append(-1.0)
            high.append(1.0)

    if not low:
        raise ValueError("At least one action type must be configured.")

    return spaces.Box(low=np.array(low), high=np.array(high), dtype=np.float32)

