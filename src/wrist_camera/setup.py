from setuptools import setup

setup(
    name='wrist_camera',
    version='0.1.0',
    packages=['wrist_camera'],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/wrist_camera']),
        ('share/wrist_camera', ['package.xml']),
    ],
    install_requires=['setuptools'],
    extras_require={'test': ['pytest']},    # tells colcon to run test/ with pytest
    entry_points={'console_scripts': ['camera = wrist_camera.node:main']},
)
