FROM ros:jazzy-ros-base
WORKDIR /ws
COPY src ./src
RUN . /opt/ros/jazzy/setup.sh && colcon build --packages-select marine_sensor_comm
ENTRYPOINT ["bash","-c","source /opt/ros/jazzy/setup.bash && source install/setup.bash && exec ros2 launch marine_sensor_comm demo.launch.py \"$@\"","demo"]
