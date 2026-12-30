from setuptools import setup

setup(
    name='part_detector',
    version='0.1.0',
    packages=['part_detector'],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/part_detector']),
        ('share/part_detector', ['package.xml']),
    ],
    install_requires=['setuptools'],
    extras_require={'test': ['pytest']},    # tells colcon to run test/ with pytest
    entry_points={'console_scripts': ['detector = part_detector.node:main']},
)
