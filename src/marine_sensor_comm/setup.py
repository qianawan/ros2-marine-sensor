from setuptools import setup
setup(name='marine_sensor_comm', version='0.1.0', packages=['marine_sensor_comm'],
 data_files=[('share/ament_index/resource_index/packages', ['resource/marine_sensor_comm']),
             ('share/marine_sensor_comm', ['package.xml']),
             ('share/marine_sensor_comm/launch', ['launch/demo.launch.py'])],
 entry_points={'console_scripts': [
   'sensor_publisher = marine_sensor_comm.sensor_publisher:main',
   'telemetry_subscriber = marine_sensor_comm.telemetry_subscriber:main']})
