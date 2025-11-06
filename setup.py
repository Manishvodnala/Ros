from setuptools import setup, find_packages

setup(
    name="ros-robotics",
    version="0.1.0",
    description="A lightweight robotics operating system",
    author="ROS Team",
    packages=find_packages(),
    install_requires=[
        "numpy>=1.21.0",
        "pyyaml>=6.0",
        "pygame>=2.1.0",
        "matplotlib>=3.5.0",
        "scipy>=1.7.0",
    ],
    python_requires=">=3.8",
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
    ],
)
