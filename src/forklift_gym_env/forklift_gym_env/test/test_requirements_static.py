from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[4]
REQUIREMENTS_FILE = PROJECT_ROOT / "requirements.txt"
README_FILE = PROJECT_ROOT / "README.md"
GITIGNORE_FILE = PROJECT_ROOT / ".gitignore"


def _requirement_lines():
    return [
        line.strip()
        for line in REQUIREMENTS_FILE.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]


def test_requirements_txt_contains_only_pip_python_dependencies():
    invalid_prefixes = ("ros-", "rclpy", "ros2", "sensor-msgs", "geometry-msgs", "std-msgs", "gazebo-msgs")
    invalid_requirements = [
        requirement
        for requirement in _requirement_lines()
        if requirement.startswith(invalid_prefixes)
    ]

    assert invalid_requirements == []


def test_requirements_txt_has_core_python_runtime_dependencies():
    requirement_names = {requirement.split("==", 1)[0].split(">=", 1)[0] for requirement in _requirement_lines()}

    assert {
        "gym",
        "matplotlib",
        "numpy",
        "opencv-python",
        "PyYAML",
        "sb3-contrib",
        "stable-baselines3",
        "tensorboard",
        "torch",
        "tqdm",
    }.issubset(requirement_names)


def test_requirements_txt_does_not_mix_gym_and_gymnasium():
    requirement_names = {requirement.split("==", 1)[0].split(">=", 1)[0] for requirement in _requirement_lines()}

    assert "gym" in requirement_names
    assert "gymnasium" not in requirement_names


def test_readme_describes_dependency_file_responsibilities():
    readme_text = README_FILE.read_text(encoding="utf-8")

    assert "ros2_pkg_requirements.txt lists ROS 2 Debian packages installed via apt." in readme_text
    assert "requirements.txt lists Python packages installed via pip." in readme_text
    assert "Note that all of them might not be required" not in readme_text


def test_readme_uses_local_ubuntu_installation_instead_of_docker():
    readme_text = README_FILE.read_text(encoding="utf-8")
    installation_section = readme_text.split("## Installation:", 1)[1].split("## Running:", 1)[0]

    assert "Local Ubuntu 22.04 + ROS2 Humble Installation" in installation_section
    assert "Docker Installation" not in installation_section
    assert "docker build" not in installation_section
    assert "docker run" not in installation_section
    assert "docker exec" not in installation_section
    assert "source /opt/ros/humble/setup.bash" in installation_section
    assert "make install_ros_deps" in installation_section
    assert "make build" in installation_section


def test_gitignore_excludes_training_artifacts():
    gitignore_text = GITIGNORE_FILE.read_text(encoding="utf-8")

    assert "ddpg_saved_models/" in gitignore_text
    assert "sb3_saved_model*/" in gitignore_text
