SHELL := /bin/bash
BUILD_FILES = log build install
ROS_SETUP ?= /opt/ros/humble/setup.bash

clean:
	rm -rf $(BUILD_FILES)

build:
	source $(ROS_SETUP) && colcon build --symlink-install

clean_build: clean build



train_sb3:
	source $(ROS_SETUP) && source install/setup.bash && ros2 run forklift_gym_env forklift_gym_env_sb3_training

train_DDPG:
	source $(ROS_SETUP) && source install/setup.bash && ros2 run forklift_gym_env forklift_gym_env_DDPG_training

gui_controller:
	source $(ROS_SETUP) && source install/setup.bash && ros2 run forklift_gym_env gui_controller

run_pytest:
	source $(ROS_SETUP) && source install/setup.bash && ros2 run forklift_gym_env forklift_gym_env_pytest 
	@make -s kill_gazebo_processes

install_ros_deps:
	sudo apt update
	xargs -a ros2_pkg_requirements.txt sudo apt install -y


install_python_deps:
	python3 -m pip install -r requirements.txt

kill_gazebo_processes:
	pkill -9 -f 'gzserver|gzclient|gazebo' || true

manual_launch: 
	source $(ROS_SETUP) && source install/setup.bash && ros2 run forklift_gym_env gui_controller & \
	export GAZEBO_PLUGIN_PATH="$${GAZEBO_PLUGIN_PATH}:$(CURDIR)/build/ros_gazebo_plugins" && \
	source $(ROS_SETUP) && source install/setup.bash && ros2 launch forklift_robot demo_launch.launch.py 

start_tensorboard:
	tensorboard --logdir logs_tensorboard

start_tensorboard_sb3:
	tensorboard --logdir sb3_tensorboard


install_requirements:
	$(MAKE) install_ros_deps
	$(MAKE) install_python_deps

start_rviz:
	source $(ROS_SETUP) && source install/setup.bash && \
	rviz2 -d src/forklift_robot/rviz/forklift_with_sensors.rviz
