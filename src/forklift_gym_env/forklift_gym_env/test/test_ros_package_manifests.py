from pathlib import Path
import xml.etree.ElementTree as ET


PROJECT_ROOT = Path(__file__).resolve().parents[4]


def _package_xml(package_name):
    return PROJECT_ROOT / "src" / package_name / "package.xml"


def _dependency_names(package_xml, tags):
    package = ET.parse(package_xml).getroot()
    names = set()
    for tag in tags:
        names.update((element.text or "").strip() for element in package.findall(tag))
    return names


def test_ros_gazebo_plugin_dependencies_are_manifest_top_level():
    package_xml = _package_xml("ros_gazebo_plugins")
    package = ET.parse(package_xml).getroot()

    top_level_dependencies = _dependency_names(package_xml, ["build_depend", "exec_depend", "depend"])
    export_dependency_tags = package.find("export").findall("depend")

    assert {"rclcpp", "gazebo", "gazebo_msgs", "gazebo_ros"}.issubset(top_level_dependencies)
    assert export_dependency_tags == []


def test_forklift_gym_env_declares_ros_runtime_dependencies():
    exec_depends = _dependency_names(_package_xml("forklift_gym_env"), ["exec_depend"])

    assert {
        "ament_index_python",
        "cv_bridge",
        "gazebo_msgs",
        "geometry_msgs",
        "launch",
        "launch_ros",
        "rclpy",
        "sensor_msgs",
        "std_msgs",
        "tf2_ros",
        "xacro",
    }.issubset(exec_depends)


def test_forklift_robot_declares_ros_runtime_dependencies():
    exec_depends = _dependency_names(_package_xml("forklift_robot"), ["exec_depend"])

    assert {
        "ament_index_python",
        "cv_bridge",
        "geometry_msgs",
        "launch",
        "launch_ros",
        "nav_msgs",
        "rclpy",
        "sensor_msgs",
        "std_msgs",
        "xacro",
    }.issubset(exec_depends)
