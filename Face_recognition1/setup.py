from setuptools import setup, find_packages

setup(
    name='FACE_RECOGNTION',
    version='1.0',
    packages=find_packages(),
    install_requires=[
        'dlib',  # Add any dependencies you need
        'face-recognition',
        # Add other dependencies as required
    ],
)
