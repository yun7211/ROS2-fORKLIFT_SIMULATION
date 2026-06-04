import pytest
import torch

from forklift_gym_env.rl.DDPG.Replay_Buffer import ReplayBuffer


@pytest.fixture
def replay_buffer_params():
    return {
        "replay_buffer_size": 5,
        "obs_dim": 3,
        "action_dim": 2,
        "batch_size": 2,
    }


@pytest.fixture
def initialize_replay_buffer(replay_buffer_params):
    return ReplayBuffer(**replay_buffer_params), replay_buffer_params


def _experience(index, obs_dim=3, action_dim=2, terminal=False):
    state = torch.arange(index, index + obs_dim, dtype=torch.float32)
    action = torch.arange(index, index + action_dim, dtype=torch.float32)
    reward = torch.tensor(float(index), dtype=torch.float32)
    next_state = state + 1.0
    term = torch.tensor(terminal)
    return state, action, reward, next_state, term


@pytest.mark.replay_buffer
def test_replay_buffer_initialization(initialize_replay_buffer):
    replay_buffer, replay_buffer_params = initialize_replay_buffer

    assert replay_buffer.replay_buffer_size == replay_buffer_params["replay_buffer_size"]
    assert replay_buffer.batch_size == replay_buffer_params["batch_size"]
    assert replay_buffer.index == 0
    assert replay_buffer.buffer_full is False

    assert replay_buffer.state_buffer.shape == (
        replay_buffer_params["replay_buffer_size"],
        replay_buffer_params["obs_dim"],
    )
    assert replay_buffer.action_buffer.shape == (
        replay_buffer_params["replay_buffer_size"],
        replay_buffer_params["action_dim"],
    )
    assert replay_buffer.reward_buffer.shape == (replay_buffer_params["replay_buffer_size"], 1)
    assert replay_buffer.next_state_buffer.shape == (
        replay_buffer_params["replay_buffer_size"],
        replay_buffer_params["obs_dim"],
    )
    assert replay_buffer.terminal_buffer.shape == (replay_buffer_params["replay_buffer_size"], 1)


@pytest.mark.replay_buffer
def test_replay_buffer_stage_commit_and_clear(initialize_replay_buffer):
    replay_buffer, _ = initialize_replay_buffer
    experiences = [_experience(0), _experience(10, terminal=True)]

    for experience in experiences:
        replay_buffer.stage_for_append(*experience)

    original_state = experiences[0][0]
    assert id(original_state) != id(replay_buffer.staged_state[0])
    assert torch.allclose(original_state, replay_buffer.staged_state[0])

    replay_buffer.commit_append()

    assert replay_buffer.index == len(experiences)
    for index, experience in enumerate(experiences):
        state, action, reward, next_state, term = experience
        assert torch.allclose(state, replay_buffer.state_buffer[index])
        assert torch.allclose(action, replay_buffer.action_buffer[index])
        assert torch.allclose(reward.reshape(1), replay_buffer.reward_buffer[index])
        assert torch.allclose(next_state, replay_buffer.next_state_buffer[index])
        assert torch.equal(term.reshape(1), replay_buffer.terminal_buffer[index])

    replay_buffer.clear_staged_for_append()
    assert replay_buffer.staged_state == []
    assert replay_buffer.staged_action == []
    assert replay_buffer.staged_reward == []
    assert replay_buffer.staged_next_state == []
    assert replay_buffer.staged_term == []


@pytest.mark.replay_buffer
def test_replay_buffer_sample_batch_shapes(initialize_replay_buffer):
    replay_buffer, replay_buffer_params = initialize_replay_buffer
    for index in range(replay_buffer_params["batch_size"]):
        replay_buffer.append(*_experience(index))

    state_batch, action_batch, reward_batch, next_state_batch, terminal_batch = replay_buffer.sample_batch()

    assert state_batch.shape == (replay_buffer_params["batch_size"], replay_buffer_params["obs_dim"])
    assert action_batch.shape == (replay_buffer_params["batch_size"], replay_buffer_params["action_dim"])
    assert reward_batch.shape == (replay_buffer_params["batch_size"], 1)
    assert next_state_batch.shape == (replay_buffer_params["batch_size"], replay_buffer_params["obs_dim"])
    assert terminal_batch.shape == (replay_buffer_params["batch_size"], 1)


@pytest.mark.replay_buffer
def test_replay_buffer_sample_batch_returns_copies():
    replay_buffer = ReplayBuffer(replay_buffer_size=1, obs_dim=3, action_dim=2, batch_size=1)
    replay_buffer.append(*_experience(3, terminal=True))

    original_state = replay_buffer.state_buffer.clone()
    original_action = replay_buffer.action_buffer.clone()
    original_reward = replay_buffer.reward_buffer.clone()
    original_next_state = replay_buffer.next_state_buffer.clone()
    original_terminal = replay_buffer.terminal_buffer.clone()

    state_batch, action_batch, reward_batch, next_state_batch, terminal_batch = replay_buffer.sample_batch()
    state_batch.fill_(99.0)
    action_batch.fill_(99.0)
    reward_batch.fill_(99.0)
    next_state_batch.fill_(99.0)
    terminal_batch.fill_(False)

    assert torch.equal(replay_buffer.state_buffer, original_state)
    assert torch.equal(replay_buffer.action_buffer, original_action)
    assert torch.equal(replay_buffer.reward_buffer, original_reward)
    assert torch.equal(replay_buffer.next_state_buffer, original_next_state)
    assert torch.equal(replay_buffer.terminal_buffer, original_terminal)


@pytest.mark.replay_buffer
def test_replay_buffer_can_sample_only_after_batch_size_entries(initialize_replay_buffer):
    replay_buffer, replay_buffer_params = initialize_replay_buffer

    assert replay_buffer.can_sample_a_batch() is False
    replay_buffer.append(*_experience(0))
    assert replay_buffer.can_sample_a_batch() is False
    replay_buffer.append(*_experience(1))
    assert replay_buffer.can_sample_a_batch() is True

    assert replay_buffer_params["batch_size"] == 2
