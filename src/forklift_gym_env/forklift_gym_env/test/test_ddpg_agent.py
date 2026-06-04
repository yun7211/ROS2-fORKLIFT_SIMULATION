import torch

from forklift_gym_env.rl.DDPG.DDPG_Agent import DDPG_Agent


class DummyTensorboardLogger:
    def add_scalar(self, *args, **kwargs):
        pass

    def add_histogram(self, *args, **kwargs):
        pass


def _make_agent(policy_update_delay=2):
    return DDPG_Agent(
        obs_dim=3,
        action_dim=2,
        actor_hidden_dims=[8],
        critic_hidden_dims=[8],
        actor_lr=1e-3,
        critic_lr=1e-3,
        initial_epsilon=0.1,
        epsilon_decay=1.0,
        min_epsilon=0.1,
        act_noise=0.1,
        target_noise=0.1,
        clip_noise_range=0.2,
        gamma=0.99,
        tau=0.005,
        max_action=torch.ones(2),
        policy_update_delay=policy_update_delay,
        logger=DummyTensorboardLogger(),
    )


def _make_agent_with_hidden_dims(actor_hidden_dims, critic_hidden_dims):
    return DDPG_Agent(
        obs_dim=3,
        action_dim=2,
        actor_hidden_dims=actor_hidden_dims,
        critic_hidden_dims=critic_hidden_dims,
        actor_lr=1e-3,
        critic_lr=1e-3,
        initial_epsilon=0.1,
        epsilon_decay=1.0,
        min_epsilon=0.1,
        act_noise=0.1,
        target_noise=0.1,
        clip_noise_range=0.2,
        gamma=0.99,
        tau=0.005,
        max_action=torch.ones(2),
        logger=DummyTensorboardLogger(),
    )


def _make_agent_without_logger():
    return DDPG_Agent(
        obs_dim=3,
        action_dim=2,
        actor_hidden_dims=[8],
        critic_hidden_dims=[8],
        actor_lr=1e-3,
        critic_lr=1e-3,
        initial_epsilon=0.1,
        epsilon_decay=1.0,
        min_epsilon=0.1,
        act_noise=0.1,
        target_noise=0.1,
        clip_noise_range=0.2,
        gamma=0.99,
        tau=0.005,
        max_action=torch.ones(2),
        logger=None,
    )


def _batch():
    state_batch = torch.randn(4, 3)
    action_batch = torch.randn(4, 2).clamp(-1.0, 1.0)
    reward_batch = torch.randn(4, 1)
    next_state_batch = torch.randn(4, 3)
    terminal_batch = torch.zeros(4, 1, dtype=torch.bool)
    return state_batch, action_batch, reward_batch, next_state_batch, terminal_batch


def test_ddpg_update_returns_none_actor_loss_when_policy_update_is_delayed():
    agent = _make_agent(policy_update_delay=2)

    first_critic_loss, first_actor_loss = agent.update(*_batch())
    second_critic_loss, second_actor_loss = agent.update(*_batch())

    assert torch.is_tensor(first_critic_loss)
    assert torch.is_tensor(first_actor_loss)
    assert torch.is_tensor(second_critic_loss)
    assert second_actor_loss is None


def test_ddpg_update_allows_logger_to_be_none():
    agent = _make_agent_without_logger()

    critic_loss, actor_loss = agent.update(*_batch())

    assert torch.is_tensor(critic_loss)
    assert torch.is_tensor(actor_loss)


def test_ddpg_target_network_parameters_are_all_frozen_with_different_model_depths():
    agent = _make_agent_with_hidden_dims(actor_hidden_dims=[8], critic_hidden_dims=[16, 8, 4])

    assert all(not param.requires_grad for param in agent.actor_target.parameters())
    assert all(not param.requires_grad for param in agent.critic_target.parameters())


def test_ddpg_update_uses_tau_as_small_target_network_step():
    agent = _make_agent(policy_update_delay=1)
    agent.tau = 0.1

    for param in agent.actor.parameters():
        param.data.fill_(10.0)
    for target_param in agent.actor_target.parameters():
        target_param.data.fill_(0.0)

    agent.update(*_batch())

    first_target_param = next(agent.actor_target.parameters())
    assert torch.allclose(first_target_param, torch.ones_like(first_target_param), atol=1e-6)


def test_ddpg_save_and_load_model_uses_configurable_directory(tmp_path):
    agent = _make_agent(policy_update_delay=1)
    model_dir = tmp_path / "models"

    agent.save_model(model_dir=model_dir)

    assert (model_dir / "actor.pkl").exists()
    assert (model_dir / "critic.pkl").exists()
    assert (model_dir / "actor_target.pkl").exists()
    assert (model_dir / "critic_target.pkl").exists()

    loaded_agent = _make_agent(policy_update_delay=1)
    loaded_agent.load_model(model_dir=model_dir)

    for saved_param, loaded_param in zip(agent.actor.parameters(), loaded_agent.actor.parameters()):
        assert torch.equal(saved_param, loaded_param)
