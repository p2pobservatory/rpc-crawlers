from setuptools import setup, find_packages

setup(
    name="misc_crawlers",
    version="0.1.0",
    description="A collection of network crawlers and connectivity checkers.",
    packages=find_packages(),
    python_requires='>=3.6',
    install_requires=[
        'requests',
        'urllib3',
    ],
    entry_points={
        'console_scripts': [
            'misc-crawlers=misc_cralwers.run:main',
        ],
    },
)
