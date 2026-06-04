import ast
from pathlib import Path
import xml.etree.ElementTree as ET


PROJECT_ROOT = Path(__file__).resolve().parents[4]
FORKLIFT_GYM_SETUP = PROJECT_ROOT / "src" / "forklift_gym_env" / "setup.py"
FORKLIFT_GYM_PACKAGE_ROOT = PROJECT_ROOT / "src" / "forklift_gym_env" / "forklift_gym_env"
PYTHON_SETUP_FILES = [
    PROJECT_ROOT / "src" / "forklift_gym_env" / "setup.py",
    PROJECT_ROOT / "src" / "forklift_robot" / "setup.py",
]
PACKAGE_XML_FILES = [
    PROJECT_ROOT / "src" / "forklift_gym_env" / "package.xml",
    PROJECT_ROOT / "src" / "forklift_robot" / "package.xml",
    PROJECT_ROOT / "src" / "ros_gazebo_plugins" / "package.xml",
]
WORLD_FILES = list((PROJECT_ROOT / "src" / "forklift_gym_env" / "worlds").glob("*.world"))
FORKLIFT_ROBOT_LAUNCH_FILES = list((PROJECT_ROOT / "src" / "forklift_robot" / "launch").glob("*.launch.py"))


def _setup_call_keywords(setup_path):
    tree = ast.parse(setup_path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and getattr(node.func, "id", None) == "setup":
            return {keyword.arg: keyword.value for keyword in node.keywords}
    raise AssertionError(f"No setup(...) call found in {setup_path}")


def _console_script_module(script_definition):
    target = script_definition.split("=", 1)[1].strip()
    return target.split(":", 1)[0]


def test_forklift_gym_env_installs_subpackages():
    keywords = _setup_call_keywords(FORKLIFT_GYM_SETUP)
    packages = keywords["packages"]

    assert isinstance(packages, ast.Call)
    assert getattr(packages.func, "id", None) == "find_packages"


def test_forklift_gym_env_console_script_modules_exist():
    keywords = _setup_call_keywords(FORKLIFT_GYM_SETUP)
    entry_points = ast.literal_eval(keywords["entry_points"])
    scripts = entry_points["console_scripts"]

    missing_modules = []
    for script in scripts:
        module_name = _console_script_module(script)
        relative_module = module_name.replace("forklift_gym_env.", "").replace(".", "/")
        module_file = FORKLIFT_GYM_PACKAGE_ROOT / f"{relative_module}.py"
        package_init = FORKLIFT_GYM_PACKAGE_ROOT / relative_module / "__init__.py"
        if not module_file.exists() and not package_init.exists():
            missing_modules.append(module_name)

    assert missing_modules == []


def test_makefile_ros2_commands_have_console_scripts():
    keywords = _setup_call_keywords(FORKLIFT_GYM_SETUP)
    entry_points = ast.literal_eval(keywords["entry_points"])
    scripts = entry_points["console_scripts"]
    script_names = {script.split("=", 1)[0].strip() for script in scripts}
    makefile_text = (PROJECT_ROOT / "Makefile").read_text(encoding="utf-8")

    missing_scripts = []
    for line in makefile_text.splitlines():
        if "ros2 run forklift_gym_env" not in line:
            continue
        command = line.split("ros2 run forklift_gym_env", 1)[1].strip().split()[0]
        if command not in script_names:
            missing_scripts.append(command)

    assert missing_scripts == []


def test_readme_make_commands_exist_in_makefile():
    makefile_text = (PROJECT_ROOT / "Makefile").read_text(encoding="utf-8")
    readme_text = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8")
    make_targets = {
        line.split(":", 1)[0]
        for line in makefile_text.splitlines()
        if line and not line.startswith("\t") and ":" in line
    }
    readme_make_commands = set()
    for line in readme_text.splitlines():
        stripped = line.strip()
        if stripped.startswith("make "):
            readme_make_commands.add(stripped.split()[1])

    assert readme_make_commands.issubset(make_targets)


def test_pytest_console_entry_has_valid_main_guard_and_marker_args():
    run_pytest = PROJECT_ROOT / "src" / "forklift_gym_env" / "forklift_gym_env" / "test" / "run_pytest.py"
    run_pytest_text = run_pytest.read_text(encoding="utf-8")

    assert 'if __name__ == "__main__":' in run_pytest_text
    assert '["-m", "replay_buffer or forklift_env"]' in run_pytest_text


def test_pytest_console_entry_accepts_forwarded_args():
    run_pytest = PROJECT_ROOT / "src" / "forklift_gym_env" / "forklift_gym_env" / "test" / "run_pytest.py"
    run_pytest_text = run_pytest.read_text(encoding="utf-8")

    assert "def main(argv=None):" in run_pytest_text
    assert "pytest.main(argv)" in run_pytest_text


def test_replay_buffer_tests_do_not_start_forklift_env():
    replay_buffer_test = PROJECT_ROOT / "src" / "forklift_gym_env" / "forklift_gym_env" / "test" / "test_replay_buffer.py"
    replay_buffer_test_text = replay_buffer_test.read_text(encoding="utf-8")

    assert "ForkliftEnv" not in replay_buffer_test_text
    assert "get_ForkliftEnv" not in replay_buffer_test_text


def test_forklift_env_tests_lazy_import_runtime_environment():
    forklift_env_test = PROJECT_ROOT / "src" / "forklift_gym_env" / "forklift_gym_env" / "test" / "test_ForkliftEnv.py"
    forklift_env_test_text = forklift_env_test.read_text(encoding="utf-8")

    assert "from forklift_gym_env.envs.Forklift_env import ForkliftEnv" not in forklift_env_test_text
    assert "from forklift_gym_env.rl.DDPG.DDPG_Agent import DDPG_Agent" not in forklift_env_test_text
    assert "from torch.utils.tensorboard import SummaryWriter" not in forklift_env_test_text


def test_makefile_does_not_use_developer_absolute_paths():
    makefile_text = (PROJECT_ROOT / "Makefile").read_text(encoding="utf-8")

    assert "/home/" not in makefile_text
    assert "C:\\" not in makefile_text


def test_makefile_is_configured_for_local_ros2_humble_workspace():
    makefile_text = (PROJECT_ROOT / "Makefile").read_text(encoding="utf-8")

    assert "ROS_SETUP ?= /opt/ros/humble/setup.bash" in makefile_text
    assert "source $(ROS_SETUP) && colcon build --symlink-install" in makefile_text
    assert "install_ros_deps:" in makefile_text
    assert "xargs -a ros2_pkg_requirements.txt sudo apt install -y" in makefile_text
    assert "python3 -m pip install -r requirements.txt" in makefile_text


def test_repository_does_not_keep_docker_runtime_entrypoints():
    docker_entrypoints = [
        path.name
        for path in PROJECT_ROOT.iterdir()
        if path.name.lower() in {"dockerfile", "docker-compose.yml", "docker-compose.yaml"}
    ]

    assert docker_entrypoints == []


def test_world_files_do_not_use_developer_absolute_paths():
    hardcoded_world_paths = {}
    for world_file in WORLD_FILES:
        world_text = world_file.read_text(encoding="utf-8")
        if "/home/" in world_text or "C:\\" in world_text:
            hardcoded_world_paths[world_file.name] = True

    assert hardcoded_world_paths == {}


def test_robot_lab_world_uses_packaged_pallet_mesh():
    robot_lab_world_text = (PROJECT_ROOT / "src" / "forklift_gym_env" / "worlds" / "robot_lab.world").read_text(encoding="utf-8")

    assert "model://pallet/meshes/pallet.dae" in robot_lab_world_text
    assert "EuroPallet.dae" not in robot_lab_world_text


def test_forklift_robot_launch_files_do_not_keep_rviz_path_todos():
    launch_files_with_stale_todo = {}
    for launch_file in FORKLIFT_ROBOT_LAUNCH_FILES:
        launch_text = launch_file.read_text(encoding="utf-8")
        if "set this path to your .rviz configuration file path" in launch_text:
            launch_files_with_stale_todo[launch_file.name] = True

    assert launch_files_with_stale_todo == {}


def test_python_setup_metadata_is_not_placeholder():
    for setup_path in PYTHON_SETUP_FILES:
        keywords = _setup_call_keywords(setup_path)
        description = ast.literal_eval(keywords["description"])
        license_name = ast.literal_eval(keywords["license"])

        assert description
        assert "TODO" not in description
        assert license_name == "Apache-2.0"


def test_ros_package_metadata_is_not_placeholder():
    for package_xml in PACKAGE_XML_FILES:
        package = ET.parse(package_xml).getroot()
        description = package.findtext("description")
        license_name = package.findtext("license")

        assert description
        assert "TODO" not in description
        assert license_name == "Apache-2.0"
