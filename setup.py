"""Package setup for dify-app-creator."""

from pathlib import Path

from setuptools import find_packages, setup

readme = Path(__file__).parent / "README.md"
long_description = readme.read_text() if readme.exists() else ""

setup(
    name="dify-app-creator",
    version="0.1.0",
    description="Python SDK for automating Dify LLM application creation, configuration, debugging, and deployment.",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="Langgenius",
    url="https://github.com/leeroopedia/workflow-langgenius-dify-application-creation",
    license="MIT",
    package_dir={"": "src"},
    packages=find_packages(where="src"),
    python_requires=">=3.10",
    install_requires=[
        "requests>=2.28.0,<3.0.0",
        "pyyaml>=6.0,<7.0.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0",
            "pytest-cov>=4.0",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
)
