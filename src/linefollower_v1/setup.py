from setuptools import find_packages, setup
import os 
from glob import glob

package_name = 'linefollower_v1'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share',package_name, 'launch'), glob('launch/*.py')),
        (os.path.join('share',package_name, 'description'), glob('description/*.xacro')),
        (os.path.join('share',package_name, 'assets'), glob('description/assets/*')),
        (os.path.join('share',package_name, 'config'), glob('config/*')),
        (os.path.join('share',package_name, 'worlds'), glob('worlds/*')),

    
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='tula345',
    maintainer_email='tula345@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            "image_analyser = linefollower_v1.image_analyser:main"
        ],
    },
)
