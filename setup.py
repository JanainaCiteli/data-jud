"""
Setup para DataJud API Client
"""
from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="datajud-api-client",
    version="1.0.0",
    author="DataJud Research Team",
    author_email="datajud@cnj.jus.br",
    description="Cliente Python para API Pública do DataJud (CNJ)",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/cnj/datajud-api-client",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Internet :: WWW/HTTP :: Dynamic Content",
        "Topic :: Legal",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=7.4.3",
            "pytest-httpx>=0.21.3",
            "black>=23.0.0",
            "flake8>=6.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "datajud-test=examples.connectivity_test:main",
            "datajud-example=examples.basic_usage:main",
        ],
    },
    include_package_data=True,
    zip_safe=False,
)


