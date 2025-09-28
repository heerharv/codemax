#!/usr/bin/env python3
"""
Setup script for AI-Powered Python Command Terminal
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="ai-terminal",
    version="1.0.0",
    author="SRMHacksWithCodemate Participant",
    author_email="participant@example.com",
    description="AI-Powered Python Command Terminal for SRMHacksWithCodemate Hackathon",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/ai-terminal",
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
        "Topic :: System :: Shells",
        "Topic :: System :: System Shells",
        "Topic :: Terminals",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "ai-terminal=ai_terminal:main",
        ],
    },
    keywords="terminal, ai, command-line, shell, hackathon, codemate",
    project_urls={
        "Bug Reports": "https://github.com/yourusername/ai-terminal/issues",
        "Source": "https://github.com/yourusername/ai-terminal",
        "Documentation": "https://github.com/yourusername/ai-terminal#readme",
    },
)
