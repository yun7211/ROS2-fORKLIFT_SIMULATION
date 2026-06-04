import logging

import numpy as np
import torch

from forklift_gym_env.logging.logger import Logger


def test_logger_uses_configured_name_and_initializes_tabular_row(tmp_path):
    logger = Logger("unit_test_logger", [], str(tmp_path / "unused.log"))

    assert logger.logger.name == "unit_test_logger"
    assert logger.current_row == {}


def test_log_tabular_records_values_and_dump_clears_row(tmp_path):
    logger = Logger("unit_test_logger_tabular", [], str(tmp_path / "unused.log"))

    logger.log_tabular("reward", 1.25)
    logger.log_tabular("episode", 3)

    assert logger.current_row == {"reward": 1.25, "episode": 3}
    dumped_row = logger.dump_tabular()

    assert dumped_row == {"reward": 1.25, "episode": 3}
    assert logger.current_row == {}


def test_log_tabular_summarizes_stored_values(tmp_path):
    logger = Logger("unit_test_logger_summary", [], str(tmp_path / "unused.log"))
    logger.store(reward=1.0)
    logger.store(reward=3.0)

    logger.log_tabular("reward")

    assert logger.current_row["reward"] == 2.0


def test_logger_does_not_duplicate_handlers_for_same_name(tmp_path):
    logger_name = "unit_test_logger_no_duplicate_handlers"
    python_logger = logging.getLogger(logger_name)
    python_logger.handlers.clear()

    try:
        Logger(logger_name, ["StreamHandler", "FileHandler"], str(tmp_path / "log_a.txt"))
        first_handler_count = len(python_logger.handlers)
        Logger(logger_name, ["StreamHandler", "FileHandler"], str(tmp_path / "log_b.txt"))

        assert first_handler_count == 2
        assert len(python_logger.handlers) == first_handler_count
    finally:
        for handler in list(python_logger.handlers):
            handler.close()
        python_logger.handlers.clear()


class _SummaryWriter:
    def __init__(self):
        self.scalars = []

    def add_scalar(self, tag, scalar_value, index):
        self.scalars.append((tag, float(scalar_value), index))


class _ConstantCritic:
    def __call__(self, state_batch, action_batch):
        return torch.full((len(state_batch), 1), 2.0)


def test_log_tensorboard_accepts_python_float_rewards_and_clears_context(tmp_path):
    logger = Logger("unit_test_logger_tensorboard", [], str(tmp_path / "unused.log"))
    logger.store(state=np.array([1.0, 2.0]), action=np.array([0.1]), reward=1.0)
    logger.store(state=np.array([3.0, 4.0]), action=np.array([0.2]), reward=2.0)
    summary_writer = _SummaryWriter()

    logger.log_tensorboard(summary_writer, _ConstantCritic(), index=7, gamma=0.5)

    assert summary_writer.scalars == [
        ("Critic/discounted_return_mean", 2.0, 7),
        ("Critic/Q_value_mean", 2.0, 7),
    ]
    assert "state" not in logger.ctx
    assert "action" not in logger.ctx
    assert "reward" not in logger.ctx
