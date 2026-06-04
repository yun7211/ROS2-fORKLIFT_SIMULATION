# 项目更新说明

## 项目主要实现功能

该项目主要实现了一个基于 ROS2 Humble、Gazebo 和 Gym 的叉车仿真与强化学习训练环境，用于训练智能体控制叉车完成自主导航、接近托盘等任务。

主要功能包括：

1. 叉车机器人模型
   - 提供叉车 URDF/Xacro 模型。
   - 配置差速运动控制、货叉关节控制和 ROS2 Controller。
   - 集成 Gazebo 仿真插件和 RViz 可视化配置。

2. Gazebo 仿真环境
   - 支持加载不同 world 文件。
   - 支持生成叉车和托盘模型。
   - 支持重置仿真、暂停/恢复物理引擎、调整实体位置等操作。

3. 强化学习 Gym 环境
   - 实现 `ForkliftEnv`，用于训练叉车智能体。
   - 支持普通 `gym.Env` 和 `gym.GoalEnv` 形式。
   - 当前任务重点是控制叉车导航到目标托盘位置。
   - 支持通过配置文件切换观测、动作、奖励函数和训练参数。

4. 强化学习算法
   - 提供自定义 PyTorch 版本的 DDPG/TD3 相关实现。
   - 支持 Stable-Baselines3 训练入口，可使用 PPO、DDPG、HER 等算法。
   - 提供训练、测试和 TensorBoard 日志记录功能。

5. 传感器与状态读取
   - 支持相机、深度相机、激光雷达、碰撞检测等传感器。
   - 提供 ROS2 subscriber/client 用于读取位姿、TF、深度图像、碰撞状态和仿真时间。

6. 手动控制工具
   - 提供 GUI 控制器，可手动控制叉车转向、移动和货叉动作。
   - 可用于调试机器人模型、控制器和 Gazebo 仿真效果。

7. 构建和运行辅助
   - Makefile 提供构建、训练、测试、启动 GUI、启动 RViz、启动 TensorBoard、清理 Gazebo 进程等命令。

## 当前仍需完善或验证的地方

说明：以下是基于当前代码状态整理后的剩余事项。包元信息、失效入口点、Python 包安装配置、依赖清单、部分硬编码路径、基础观测/奖励/日志/DDPG 逻辑等问题已在下方“已完成完善项”中记录。

1. ROS2/Gazebo 运行链路仍需实机验证
   - 当前本地环境未启动 ROS2/Gazebo，因此尚未验证 `ForkliftEnv.reset()`、`ForkliftEnv.step()`、world 加载、模型生成、controller 激活和 Gazebo service 调用是否能端到端跑通。
   - `test_ForkliftEnv.py` 已被隔离为显式集成测试脚手架，后续应在具备 ROS2 Humble 和 Gazebo 的机器上设置 `RUN_FORKLIFT_ENV_TESTS=1` 后运行。

2. 仿真模型和控制器参数仍需环境调校
   - `forklift_robot` 的 URDF/Xacro、controller 配置、车轮尺寸、货叉 joint limit、相机朝向和 Gazebo 插件参数仍包含需要实测确认的 TODO。
   - 这些参数直接影响仿真稳定性、机器人运动表现和传感器视角，不适合在无仿真环境下凭静态代码判断。

3. 奖励权重和训练目标仍需实验校准
   - 奖励函数的明确代码缺陷已补单元测试并修复，但 `collision_penalty`、距离奖励权重、角度代价、目标达成阈值等仍需要训练实验验证。
   - 后续应记录不同配置下的收敛表现、碰撞率、成功率和 episode reward 曲线。

4. 动作边界和控制尺度仍需和真实 controller 对齐
   - 动作空间已能按配置组合差速控制和货叉控制，但速度、角速度、货叉行程等数值边界仍主要依赖当前代码约定。
   - 后续应从 ROS2 controller 限制、URDF joint limit 或配置文件中统一动作尺度，避免训练输出和仿真控制范围不一致。

5. 并行仿真能力仍未实现
   - 项目仍以单个 Gazebo/ForkliftEnv 实例为主，训练效率会受限。
   - 基础功能稳定后，可考虑独立 Gazebo 实例管理、向量化环境或多进程训练方案。

6. 文档仍可继续拆分和补充运行故障排查
   - README 已同步当前依赖和命令状态，但仍较长。
   - 后续适合拆分安装、训练、模型、环境、算法、测试和常见问题文档，并补充 Gazebo 残留进程、插件路径、ROS2 workspace source 顺序等排障说明。

## 建议优先级

1. 在具备 ROS2/Gazebo 环境的机器上优先验证 `ForkliftEnv` reset/step、world 加载、controller 激活和基础手动控制。
2. 基于实测结果调校 URDF/controller、动作边界、奖励权重和目标判定阈值。
3. 补充少量关键集成测试，覆盖 Gazebo service、传感器消息、控制 publisher 和环境关闭清理。
4. 整理 README 为分主题文档，并补充常见运行错误排查。
5. 在基础功能稳定后，再考虑并行仿真和更高效的强化学习训练流程。

## 本地轻量验证摘要

由于当前本地没有 ROS2/Gazebo 运行环境，本次没有启动项目、没有运行仿真、没有执行完整训练。已完成的验证集中在纯 Python 单元测试和静态配置检查，覆盖范围包括：

1. 包安装、入口点、Makefile/README 一致性、package/setup 元信息和 world 文件硬编码路径检查。
2. 依赖清单、`.gitignore`、配置资源路径和 YAML 安全读取检查。
3. replay buffer、Logger、奖励函数、观测扁平化、DDPG agent 等不依赖仿真的纯单元测试。
4. 传感器 subscriber/client 的静态结构检查，包括调试入口、节点命名、消息转换和服务等待边界。
5. DDPG/SB3 训练入口的静态检查，包括观测/动作维度计算、模型名一致性、`render_mode` 参数、固定 sleep 和调试 stub 清理。

代表性轻量验证命令包括：

- `python -m pytest src\forklift_gym_env\forklift_gym_env\test\test_env_config_static.py -q`
- `python -m pytest src\forklift_gym_env\forklift_gym_env\test\test_packaging_config.py -q`
- `python -m pytest src\forklift_gym_env\forklift_gym_env\test\test_ddpg_agent.py -q`
- `python -m pytest src\forklift_gym_env\forklift_gym_env\test\test_requirements_static.py -q`
- `python -m pytest src\forklift_gym_env\forklift_gym_env\test\test_subscriber_static.py -q`

未验证范围：ROS2 launch、Gazebo world 实际加载、controller 激活、service 调用、传感器真实消息流、`ForkliftEnv.reset()/step()` 端到端行为和训练收敛效果。

## 已完成完善项

1. 修复 ROS2 Python 包安装配置
   - `forklift_gym_env/setup.py` 已改为使用 `find_packages()`，确保 `envs`、`rl`、`gui_controller`、`logging`、`test` 等子包可以被安装。
   - 已为缺失的子包目录补充 `__init__.py`。

2. 清理失效运行入口
   - 已移除当前代码库中不存在的 `forklift_gym_env_HER_DDPG_training` 和 `openai_gym_env_DDPG` console script。
   - 已同步移除 Makefile 中对应的失效目标。

3. 补齐包元信息
   - 已将 `forklift_gym_env`、`forklift_robot`、`ros_gazebo_plugins` 的包描述从 TODO 占位改为实际说明。
   - 已将相关 package/setup license 字段统一为 `Apache-2.0`。

4. 移除开发者本机硬编码路径
   - `manual_launch` 中的 Gazebo 插件路径已改为基于当前仓库目录的 `$(CURDIR)/build/ros_gazebo_plugins`。

5. 增加基础回归测试
   - 新增静态测试检查 console script 模块是否存在、Makefile 命令是否有对应入口、包元信息是否仍为 TODO、Makefile 是否包含开发者绝对路径。
   - 当前测试命令：`python -m pytest src/forklift_gym_env/forklift_gym_env/test/test_packaging_config.py -q`。

6. 修复配置文件资源路径
   - 训练入口不再硬编码 `build/forklift_gym_env/.../config` 路径。
   - 新增 `forklift_gym_env.paths`，通过包资源解析训练配置和测试配置。
   - `setup.py` 已声明 `config/*.yaml` 和 `test/*.yaml` 包数据。

7. 完善动作配置和货叉动作接线
   - 已修复 `ActionType.FORK_JOINT_CONT` 的拼写，统一为 `fork_joint_control`。
   - 动作空间会根据 `action_types` 配置组合差速控制二维动作和货叉控制一维动作。
   - `ForkliftEnv.step()` 已从动作向量中读取货叉动作并发布到货叉关节控制器，不再固定发送 `[0.0]`。

8. 修复 pytest 运行入口
   - `forklift_gym_env.test.run_pytest` 已修复 `__main__` 判断。
   - pytest marker 参数已改为 `["-m", "replay_buffer or forklift_env"]`。

9. 补齐 ROS package 依赖声明
   - `forklift_gym_env/package.xml` 已补充实际运行所需的 ROS runtime 依赖，例如 `rclpy`、`gazebo_msgs`、`geometry_msgs`、`sensor_msgs`、`tf2_ros`、`launch_ros`、`xacro` 等。
   - `forklift_robot/package.xml` 已补充 launch、传感器消息、RViz、Gazebo、控制器和机器人状态发布相关依赖。
   - `ros_gazebo_plugins/package.xml` 已将 `rclcpp`、`gazebo`、`gazebo_msgs`、`gazebo_ros` 依赖移到 manifest 顶层，避免把依赖错误写在 `<export>` 中。

10. 完善 pytest 参数转发
    - `forklift_gym_env.test.run_pytest.main()` 已支持传入自定义 pytest 参数。
    - 未传参时仍默认运行 `replay_buffer or forklift_env` marker。

11. 增加奖励函数单元测试并修复明确缺陷
    - 新增不依赖 ROS/Gazebo 启动的奖励函数测试。
    - 修复 `calc_reward_L2_dist()` 在 GoalEnv 未达成目标时返回 `None` 的问题，现在会返回与普通环境一致的距离惩罚。
    - 修复碰撞惩罚函数使用 `CollisionDetectionSubscriber` 但未导入的问题。

12. 补齐碰撞检测观测的基础扁平化处理
    - `flatten_and_concatenate_observation()` 已支持 `collision_detection` 观测类型。
    - 碰撞检测观测会被转换为 1 维数值特征：当前所有 link 的 collision state 总数。
    - observation space 的 `observation` 维度已改为按配置动态计算，避免启用碰撞观测或货叉动作后维度仍固定不变。

13. 修复普通 Gym 环境下 `latest_action` 观测不一致
    - 默认配置声明了 `latest_action`，普通 `gym.Env` flatten 逻辑现在会真正把动作向量拼入观测。
    - observation space 维度计算已同步计入 `latest_action` 的动作维度。
    - DDPG 训练入口的比例控制器初始化已增加维度保护，不再假设观测维度固定为 2。

14. 补充碰撞惩罚奖励测试
    - 新增 dict 结构 collision observation 的碰撞惩罚测试，覆盖地面接触过滤和重复非地面对象去重。
    - 清理 `calc_reward_collision_penalty()` 中已经过期的“不会工作”注释。

15. 补充观测扁平化行为测试
    - 新增不启动 ROS/Gazebo 的观测工具测试，直接验证 `flatten_and_concatenate_observation()` 输出。
    - 覆盖普通 `gym.Env` 下 `latest_action` 和 collision state 总数是否进入观测向量。
    - 覆盖 `GoalEnv` 下 `observation`、`achieved_goal`、`desired_goal` 的基础输出结构。

16. 精简 pip 依赖清单
    - `requirements.txt` 已从开发环境冻结列表整理为项目直接使用的 Python pip 依赖。
    - ROS 2 Debian 包不再混入 `requirements.txt`，继续由 `ros2_pkg_requirements.txt` 和 `package.xml` 管理。
    - 已移除未被当前代码直接使用且容易与 `gym` 混淆的 `gymnasium` 依赖。

17. 移除实体重置流程中的固定等待
    - `SimulationController.change_entity_location()` 已移除 DeleteEntity 后的固定 `sleep(3)`。
    - 实体删除流程依赖 `rclpy.spin_until_future_complete()` 等待服务响应完成，避免无条件等待拖慢 reset。
    - 新增静态回归测试，防止该流程重新引入固定 sleep。

18. 补充雷达和里程计 subscriber 的基础数据转换
    - `lidar_scan_subscriber.py` 已新增 `message_to_dict()`，将 `LaserScan` 的 header、角度、距离范围、ranges、intensities 转为字典。
    - `odom_subscriber.py` 已新增 `message_to_dict()`，将 `Odometry` 的 header、child frame、pose、twist 转为字典。
    - callback 会保存最新转换结果，便于调试和后续测试复用。

19. 同步 README 与当前依赖和命令状态
    - README 的依赖说明已更新为：`ros2_pkg_requirements.txt` 管理 ROS 2 apt 依赖，`requirements.txt` 管理 pip 依赖。
    - 新增 README/Makefile 静态一致性测试，防止 README 引用不存在的 make 目标。
20. 将 replay buffer 测试改为纯单元测试
    - `test_replay_buffer.py` 不再导入或创建 `ForkliftEnv`，避免单元测试隐式启动 ROS/Gazebo 仿真环境。
    - 测试改为使用固定 observation/action 维度和手工构造的 transition，覆盖初始化、stage/commit、采样条件和 batch shape。
    - 新增静态守护测试，防止 replay buffer 测试重新依赖 `ForkliftEnv`。
21. 隔离 ForkliftEnv 集成测试入口
    - `test_ForkliftEnv.py` 不再在模块收集阶段导入 `ForkliftEnv`、DDPG agent 或 TensorBoard，避免无 ROS2 环境下 pytest collection 失败。
    - ForkliftEnv 测试改为显式集成测试脚手架，默认跳过；只有设置 `RUN_FORKLIFT_ENV_TESTS=1` 且具备 ROS2/Gazebo 环境时才会懒加载运行。
    - `pytest.ini` 已补充 `forklift_env` marker 声明，避免轻量测试产生未知 marker 警告。
22. 完善实体状态客户端和 TF frame listener 的基础结构
    - `GetEntityStateClient` 已改为继承 `rclpy.node.Node`，初始化时创建并复用 `/gazebo/get_entity_state` client，避免每次查询都临时创建/销毁 node。
    - `/gazebo/get_entity_state` 服务等待已改为有上限的重试流程，服务长期不可用时会抛出 `TimeoutError`，避免无限等待。
    - `FrameListener` 的目标 frame 和源 frame 已参数化，默认从 `world` 查询 `chassis_bottom_link`，并移除原先硬编码 `odom` 的 TODO。
23. 增加深度相机观测压缩配置和调试入口修复
    - `DepthCameraRawImageSubscriber` 已抽出 `process_depth_camera_image()`，统一处理深度图像的可选 resize、归一化和 `float32` 转换。
    - subscriber 构造函数支持 `env=None` 调试模式，修复原先 `main()` 无参创建 subscriber 会与构造函数签名不匹配的问题。
    - 配置文件新增 `depth_camera_raw_image_observation_shape`，默认将深度图像观测从 `[480, 640]` 压缩到 `[120, 160]`，降低启用深度图像时 replay buffer 的空间压力。
    - `ForkliftEnv` 会把该配置传给深度相机 subscriber，observation space 维度也会优先使用压缩后的观测尺寸。
24. 补齐 ForkliftEnv 关闭时的 ROS node 清理
    - `ForkliftEnv.close()` 现在会在 `rclpy.shutdown()` 前销毁 `get_ros_clock_client`、`get_entity_state_client`、深度相机 subscriber、控制 publisher、碰撞 subscriber 和 `simulation_controller_node`。
    - 新增静态回归测试，防止环境持有的 ROS node 在 close 阶段遗漏 `destroy_node()`。
    - 移除深度相机观测中已过期的 replay buffer 空间占用 TODO，相关问题已由观测尺寸压缩配置缓解。
25. 修复 TF subscriber 调试入口和默认数据保存
    - `ForkliftRobotTfSubscriber` 构造函数现在支持 `cb=None`，未传入自定义 callback 时会使用内置 `listener_callback()`。
    - 内置 callback 会保存 `latest_tf_message`，便于调试和后续观测处理复用。
    - `main()` 中的调试节点变量名已从错误的 `depth_camera_raw_image_subscriber` 改为 `tf_subscriber`，无参运行入口不再与构造函数签名冲突。
26. 移除 world 文件中的开发者本机 mesh 路径
    - `robot_lab.world` 中四处 `/home/ksatyaki/.../EuroPallet.dae` 绝对路径已替换为仓库自带托盘模型的 `model://pallet/meshes/pallet.dae`。
    - 新增静态回归测试，检查 `forklift_gym_env/worlds/*.world` 不再包含 `/home/` 或 Windows 绝对路径。
    - 新增静态测试确认 `robot_lab.world` 使用已打包的 pallet mesh，避免依赖外部开发者工作区。
27. 整理 collision_penalty 奖励在 GoalEnv 和普通 Env 下的输入处理
    - `calc_reward_collision_penalty()` 已集中处理 GoalEnv 的 `info["observation"]` 和普通 Env 的 `observation` 输入，减少重复分支。
    - reward factory 中过期的“需要更新参数”的 TODO 已移除，因为 GoalEnv 路径已经通过 `achieved_goal`、`desired_goal`、`info` 调用并覆盖测试。
    - 新增单元测试验证 GoalEnv reward factory 能通过 `info["observation"]["collision_detection_observations"]` 计算碰撞惩罚，并继续对重复非地面碰撞去重。
28. 清理 ForkliftEnv.step() 中的无条件调试输出
    - `ForkliftEnv.step()` 不再直接 `print()` reward 和 action，避免训练/测试时绕过 `verbose` 配置和 logger 产生噪声输出。
    - 新增静态回归测试，防止 step 流程重新引入无条件 `print()`。
29. 修复 DDPG 训练入口的观测/动作维度计算
    - `train_DDPG.py` 的训练和测试路径已将 `sum(space.shape)` 改为 `int(np.prod(space.shape))`，避免多维观测或动作空间下维度计算错误。
    - 移除原先关于 `sum()` 应改为 `np.prod()` 的 TODO。
    - 新增静态回归测试，防止 DDPG 入口重新使用脆弱的 `sum(shape)` 计算方式。
30. 修复 DDPG 训练日志记录对标量 reward 的错误假设
    - `train_DDPG.py` 不再对 `reward` 直接调用 `.copy()`，避免 reward 为 Python `float` 时训练循环报错。
    - reward 日志值已改为 `np.asarray(reward).copy()`，兼容标量和 numpy 类型，并保持 `Logger.log_tensorboard()` 后续 `.item()` 使用方式。
    - 新增静态回归测试，防止训练入口重新写回 `reward.copy()`。
31. 移除 DDPG 训练/测试循环中的固定 sleep 等待
    - `train_DDPG.py` 已移除 episode reset 后的固定 `time.sleep(3)`，避免训练流程依赖无条件等待。
    - 已删除相关 `import time` 和旧的 `time.sleep(15.0)` 注释，减少后续维护误导。
    - 新增静态回归测试，防止 DDPG 入口重新引入固定 sleep。
32. 补齐 Logger 的基础 tabular 行为
    - `Logger` 现在使用构造函数传入的 logger name，不再固定为 `MyCustomLogger`。
    - `log_tabular()` 会记录当前 tabular row，并在未显式传值时从 `store()` 保存的同名数据中计算均值。
    - `dump_tabular()` 现在会输出并清空当前 row，同时返回本次 dump 的字典结果，便于测试和后续调用复用。
    - 新增纯单元测试覆盖 logger name、tabular row 记录/清空和 stored values 汇总。
33. 防止 Logger 重复添加 handler
    - `Logger` 现在在配置同名 Python logger 时会先关闭并移除已有 handler，再按当前配置重新添加，避免重复初始化导致日志重复写入。
    - 新增纯单元测试覆盖同名 logger 多次创建时 handler 数量不增长。
34. 修复 Logger.log_tensorboard 对 reward 类型的兼容性
    - `Logger.log_tensorboard()` 现在可处理 Python `float`、numpy 标量等 reward 值，不再假设每个 reward 都有 `.item()`。
    - state/action 转 tensor 前会先经 `np.asarray()` 规整，避免 list of ndarray 触发低效转换警告。
    - 本项只运行 logger 相关轻量验证，避免不必要的大量测试。
35. 明确 ReplayBuffer 采样返回副本的行为
    - `ReplayBuffer.sample_batch()` 保留对采样 batch 的 `.clone()`，避免训练代码修改返回 tensor 时污染底层 replay buffer。
    - 删除源码中关于是否保留 `.clone()` 的不确定 TODO。
    - 新增纯单元测试覆盖采样结果被外部修改后，buffer 内原始 state、action、reward、next_state 和 terminal 数据保持不变。
    - 本项只运行 replay buffer 相关轻量验证：`python -m pytest src\forklift_gym_env\forklift_gym_env\test\test_replay_buffer.py -q`。
36. 补齐 ForkliftEnv 的 Gym seed 接口
    - `ForkliftEnv` 现在实现 `seed(seed=None)`，使用 `gym.utils.seeding.np_random()` 初始化环境随机数生成器。
    - `reset()` 已支持 `seed` 和 `options` 参数，兼容常见 Gym reset 调用形式，同时保持当前旧 Gym 风格的 observation 返回值。
    - DDPG 训练入口中的 `env.seed(42)` 已有对应实现，删除原先“不确定是否可用”的 TODO。
    - 本项只运行接口相关静态验证：`python -m pytest src\forklift_gym_env\forklift_gym_env\test\test_env_config_static.py -q`。
37. 修复 SB3 TQC_HER 测试阶段加载模型名不一致
    - `train_sb3.py` 中 `TQC_HER` 分支训练保存为 `sb3_saved_model TQC_HER`，测试加载现在也使用同一模型名。
    - 新增静态回归测试，防止再次把 `TQC_HER` 分支错误加载为 `sb3_saved_model TQC`。
    - 本项只运行 SB3/环境配置相关轻量验证：`python -m pytest src\forklift_gym_env\forklift_gym_env\test\test_env_config_static.py -q`。
38. 修复 SB3 DDPG 分支误用 Pendulum 调试环境
    - `train_sb3.py` 的 `DDPG` 分支已恢复为 `ForkliftEnv(config_path=config_path, use_GoalEnv=False)`，不再临时创建 `Pendulum-v1`。
    - 清理 DDPG 分支中的调试打印和过期固定 sleep 注释，避免训练入口输出无意义噪声或误导后续维护。
    - 新增静态回归测试，确认 SB3 DDPG 分支使用叉车环境而不是 Pendulum 调试 stub。
    - 本项只运行 SB3/环境配置相关轻量验证：`python -m pytest src\forklift_gym_env\forklift_gym_env\test\test_env_config_static.py -q`。
39. 改进 YAML 配置读取安全性
    - `read_yaml_config()` 已从 `yaml.load(..., Loader=yaml.FullLoader)` 改为 `yaml.safe_load()`，配置文件只解析普通 YAML 数据结构。
    - 新增静态回归测试，防止配置读取重新使用宽松的 `yaml.load()`。
    - 本项只运行环境配置相关轻量验证：`python -m pytest src\forklift_gym_env\forklift_gym_env\test\test_env_config_static.py -q`。
40. 修复 DDPG 延迟策略更新时的返回值错误
    - `DDPG_Agent.update()` 现在会先初始化 `actor_loss = None`，只有实际执行 actor 更新时才返回 actor loss tensor。
    - 当 `policy_update_delay > 1` 且当前 step 不更新 actor 时，函数返回 `(critic_loss, None)`，避免原先 `actor_loss` 未定义导致训练中断。
    - 新增纯 PyTorch 单元测试覆盖连续两次 update：第一次返回 actor loss，第二次因延迟更新返回 `None`。
    - 本项只运行 DDPG agent 相关轻量验证：`python -m pytest src\forklift_gym_env\forklift_gym_env\test\test_ddpg_agent.py -q`。
41. 修复 ROS clock subscriber 调试入口和节点命名
    - `ForkliftRobotRosClockSubscriber` 构造函数现在支持 `env=None`，调试入口可无参创建 subscriber。
    - subscriber 会保存 `latest_ros_clock`，传入 env 时仍同步更新 `env.ros_clock`。
    - node 名已从错误的 `forklift_robot_tf_subscriber` 改为 `forklift_robot_ros_clock_subscriber`。
    - 清理 controller publisher 和 clock subscriber 中遗留的调试打印注释。
    - 本项只运行 subscriber 相关静态验证：`python -m pytest src\forklift_gym_env\forklift_gym_env\test\test_subscriber_static.py -q`。
42. 修正 DDPG 目标网络 soft update 公式
    - `DDPG_Agent.update()` 中 actor/critic target network 的 Polyak 更新已改为 `target = (1 - tau) * target + tau * online`。
    - 原实现把 `tau` 用在旧 target 权重上，会导致 `tau` 很小时 target 网络几乎直接跳到 online 网络，违背 DDPG/TD3 常见 soft update 语义。
    - 新增纯 PyTorch 单元测试确认 `tau=0.1` 时 target 参数只向 online 参数移动 10%。
    - 本项只运行 DDPG agent 相关轻量验证：`python -m pytest src\forklift_gym_env\forklift_gym_env\test\test_ddpg_agent.py -q`。
43. 改进 DDPG 模型保存/加载路径
    - `DDPG_Agent.save_model()` 和 `load_model()` 现在支持传入 `model_dir`，默认保存到 `ddpg_saved_models/`。
    - actor、critic、target 网络文件名集中定义，避免四个 `.pkl` 文件直接散落在当前运行目录。
    - 新增纯 PyTorch 单元测试，使用 pytest 临时目录验证模型文件生成和 actor 参数可正确加载。
    - 本项只运行 DDPG agent 相关轻量验证：`python -m pytest src\forklift_gym_env\forklift_gym_env\test\test_ddpg_agent.py -q`。
44. 收敛 GetEntityStateClient 调试输出
    - `get_entity_state_client.py` 的调试 `main()` 已新增 `--debug` 参数。
    - 查询 `/gazebo/get_entity_state` 的结果默认不再无条件 `print()` 到 stdout，只有显式传入 `--debug` 时才打印。
    - 新增静态回归测试确认调试输出受 `args.debug` 控制。
    - 本项只运行 subscriber 相关静态验证：`python -m pytest src\forklift_gym_env\forklift_gym_env\test\test_subscriber_static.py -q`。
45. 修复 DDPG target network 参数冻结逻辑
    - `DDPG_Agent` 初始化时不再用 `zip(actor_target.parameters(), critic_target.parameters())` 同时冻结两个 target 网络。
    - actor target 和 critic target 现在分别完整遍历，避免两者网络深度不同导致较长网络末尾参数没有被冻结。
    - 清理 DDPG agent 中已过期的 target network train/eval TODO 和未使用的 `deepcopy` import。
    - 新增纯 PyTorch 单元测试，使用不同 actor/critic hidden layer 深度确认所有 target 参数均为 `requires_grad=False`。
    - 本项只运行 DDPG agent 相关轻量验证：`python -m pytest src\forklift_gym_env\forklift_gym_env\test\test_ddpg_agent.py -q`。
46. 修复 DDPG 无 TensorBoard logger 时 update 报错
    - `DDPG_Agent` 构造函数允许 `logger=None`，现在 `log_gradients_in_model()`、`log_training_losses()` 和 `log_residual_variance()` 会在 logger 为空时直接 no-op。
    - 避免自定义 DDPG agent 在不接 TensorBoard logger 的场景下执行 `update()` 时因 `logger.add_scalar()` 报错。
    - 新增纯 PyTorch 单元测试，覆盖 `logger=None` 时 agent 仍可完成一次 update。
    - 本项只运行 DDPG agent 相关轻量验证：`python -m pytest src\forklift_gym_env\forklift_gym_env\test\test_ddpg_agent.py -q`。
47. 整理 UPDATE.md 当前剩余事项并补齐 render metadata
    - `UPDATE.md` 顶部“需要完善的地方”已更新为当前仍需完善或验证的事项，避免继续列出已修复的包元信息、入口点、依赖、观测和训练代码问题。
    - `ForkliftEnv.metadata` 已补齐 `render_fps: 4`，移除对应 TODO 注释。
    - 新增静态回归测试确认 `ForkliftEnv.metadata` 声明 `render_fps`。
    - 本项只运行环境配置相关轻量验证：`python -m pytest src\forklift_gym_env\forklift_gym_env\test\test_env_config_static.py -q`。
48. 修复 ForkliftEnv render_mode 参数被忽略的问题
    - `ForkliftEnv.__init__(render_mode=...)` 现在会优先使用外部传入的 `render_mode`，未传入时才回退到配置文件中的 `render_mode`。
    - `render_mode` 支持字符串或列表形式，内部统一规整为列表后再校验。
    - 新增静态回归测试，防止初始化逻辑重新固定为只读取 `self.config["render_mode"]`。
    - 本项只运行环境配置相关轻量验证：`python -m pytest src\forklift_gym_env\forklift_gym_env\test\test_env_config_static.py -q`。
49. 清理 forklift_robot launch 文件中过期的 RViz 路径 TODO
    - `forklift_robot/launch/*.launch.py` 中 RViz 配置路径已经通过 `get_package_share_directory(pkg_name)` 解析，旧的“set this path”TODO 已移除。
    - 新增静态回归测试，防止 launch 文件重新保留该类过期 RViz 路径 TODO。
    - 本项只运行 packaging/launch 配置相关轻量验证：`python -m pytest src\forklift_gym_env\forklift_gym_env\test\test_packaging_config.py -q`。
50. 忽略训练模型产物
    - `.gitignore` 已补充 `ddpg_saved_models/` 和 `sb3_saved_model*/`，避免 DDPG/SB3 训练产物进入版本控制。
    - 新增轻量静态测试确认训练模型目录已被忽略。
    - 本项只运行依赖/仓库配置相关轻量验证：`python -m pytest src\forklift_gym_env\forklift_gym_env\test\test_requirements_static.py -q`。
51. 改为本地 Ubuntu 22.04 + ROS2 Humble 非 Docker 运行说明
    - README 的安装部分已从 Docker/容器流程改为本地 Ubuntu 22.04、ROS2 Humble、Gazebo 11 工作区流程。
    - 已删除仓库根目录旧的 `Dockerfile`，避免继续以容器入口作为默认运行方式。
    - Makefile 已增加 `ROS_SETUP ?= /opt/ros/humble/setup.bash`，`build`、训练、GUI、pytest、RViz 等目标会先 source ROS2 Humble 环境。
    - Makefile 已拆分 `install_ros_deps` 和 `install_python_deps`，`install_requirements` 现在组合执行本地 apt 和 pip 依赖安装。
    - `clean` 改为 `rm -rf`，`kill_gazebo_processes` 改为无进程时也不会失败的 `pkill ... || true`。
    - 新增静态测试确认 README 不再使用 Docker 安装命令，并确认 Makefile 面向本地 ROS2 Humble 工作区。
    - 本项只运行 README/Makefile 相关轻量验证：`python -m pytest src\forklift_gym_env\forklift_gym_env\test\test_requirements_static.py -q` 和 `python -m pytest src\forklift_gym_env\forklift_gym_env\test\test_packaging_config.py -q`。
