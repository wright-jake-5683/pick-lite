from setuptools import setup

setup(
    name='pick_policy',
    version='0.1.0',
    packages=['pick_policy'],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/pick_policy']),
        ('share/pick_policy', ['package.xml']),
    ],
    install_requires=['setuptools'],
    extras_require={'test': ['pytest']},  # tells colcon to run test/ with pytest
    entry_points={'console_scripts': ['policy = pick_policy.node:main', 'sorter = pick_policy.sorter:main']},
)
