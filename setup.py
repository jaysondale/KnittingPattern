"""Setup configuration for knitting pattern generator."""

from setuptools import setup, find_packages

setup(
    name='knitting-pattern',
    version='1.0.0',
    description='Generate knitting patterns from images',
    author='Your Name',
    package_dir={'': 'src'},
    packages=find_packages(where='src'),
    install_requires=[
        'Pillow>=10.0.0',
        'click>=8.1.0',
        'scikit-learn>=1.3.0',
        'numpy>=1.24.0',
    ],
    entry_points={
        'console_scripts': [
            'knitting-pattern=knitting_pattern.cli:cli',
        ],
    },
    python_requires='>=3.9',
)
