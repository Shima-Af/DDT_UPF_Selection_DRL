"""Setup script for UPF Digital Twin."""

from setuptools import setup, find_packages
from pathlib import Path

# Read long description from README
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding='utf-8')

# Read requirements
requirements = []
with open('requirements.txt', 'r') as f:
    requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]

dev_requirements = []
with open('requirements-dev.txt', 'r') as f:
    dev_requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]

setup(
    name='upf-digital-twin',
    version='0.1.0',
    author='Your Name',
    author_email='your.email@example. com',
    description='Data-Driven Digital Twin for UPF Selection and Optimization',
    long_description=long_description,
    long_description_content_type='text/markdown',
    url='https://github.com/yourusername/upf-digital-twin',
    project_urls={
        'Bug Tracker': 'https://github.com/yourusername/upf-digital-twin/issues',
        'Documentation': 'https://github.com/yourusername/upf-digital-twin/blob/main/README.md',
        'Source Code': 'https://github.com/yourusername/upf-digital-twin',
    },
    packages=find_packages(where='src'),
    package_dir={'': 'src'},
    classifiers=[
        'Development Status :: 3 - Alpha',
        'Intended Audience :: Science/Research',
        'Intended Audience :: Developers',
        'Topic :: Scientific/Engineering :: Artificial Intelligence',
        'Topic :: System :: Networking',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Operating System :: OS Independent',
    ],
    python_requires='>=3.8',
    install_requires=requirements,
    extras_require={
        'dev': dev_requirements,
        'api': [
            'fastapi>=0.100.0',
            'uvicorn>=0.22.0',
        ],
        'monitoring': [
            'prometheus-client>=0.16.0',
            'influxdb-client>=1.30.0',
        ],
        'all': dev_requirements + [
            'fastapi>=0.100.0',
            'uvicorn>=0.22.0',
            'prometheus-client>=0.16.0',
            'influxdb-client>=1.30.0',
        ],
    },
    entry_points={
        'console_scripts': [
            'upf-twin=src.cli:main',
            'upf-train=src.cli:train',
            'upf-simulate=src.cli:simulate',
            'upf-dashboard=src.cli:dashboard',
        ],
    },
    include_package_data=True,
    package_data={
        'upf_digital_twin': [
            'config/*.yaml',
            'data/examples/*.csv',
        ],
    },
    zip_safe=False,
    keywords=[
        'digital-twin',
        'reinforcement-learning',
        'upf',
        '5g',
        'optimization',
        'machine-learning',
        'surrogate-models',
    ],
)