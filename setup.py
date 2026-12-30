from setuptools import setup, find_packages

with open("requirements.txt") as f:
    requirements = f.read().splitlines()

setup(
    name="JOB ANALYSER WITH ELK STACK",
    version="1.0.0",
    author="Rohan Jha",
    packages=find_packages(),
    install_requires=requirements,
)