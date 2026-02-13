"""Setup configuration for Nymbis EC2 Health Check API."""

from setuptools import setup, find_packages

setup(
    name="nymbis",
    version="0.1.0",
    description="AWS EC2 Health Check API with audit logging",
    author="Nymbis Operations",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[
        "Flask==3.0.2",
        "boto3==1.34.50",
        "botocore==1.34.50",
    ],
    extras_require={
        "dev": [
            "pytest==8.0.2",
            "pytest-cov==4.1.0",
        ],
    },
)
