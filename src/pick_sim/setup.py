from glob import glob

from setuptools import setup

setup(
    name='pick_sim',
    version='0.1.0',
    packages=['pick_sim'],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/pick_sim']),
        ('share/pick_sim', ['package.xml']),
        *[('share/pick_sim/' + d, glob(d + '/*')) for d in ('launch', 'models', 'worlds', 'config')],
    ],
    install_requires=['setuptools'],
    extras_require={'test': ['pytest']},  # tells colcon to run test/ with pytest
    entry_points={
        'console_scripts': ['mujoco = pick_sim.mujoco_node:main', 'gazebo_driver = pick_sim.gazebo_driver:main']
    },
)
