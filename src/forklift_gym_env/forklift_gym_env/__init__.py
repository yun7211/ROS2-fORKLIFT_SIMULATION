try:
    from gym.envs.registration import register
except ModuleNotFoundError:
    register = None


if register is not None:
    # ForkliftEnv supports both gym.Env and gym.GoalEnv.
    register(
        id='forklift_gym_env/ForkliftWorld-v0',
        entry_point='forklift_gym_env.envs.Forklift_env:ForkliftEnv',
    )
