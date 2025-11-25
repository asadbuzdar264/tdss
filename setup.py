from setuptools import setup, find_packages

setup(
    name="antigravity_trading",
    version="0.1.0",
    description="A modular, high-performance algorithmic trading system.",
    author="Antigravity Team",
    packages=find_packages(exclude=["tests", "tests.*"]),
    install_requires=[
        "pandas>=2.0.0",
        "numpy>=1.24.0",
        "ccxt>=4.0.0",
        "websockets>=11.0",
        "streamlit>=1.25.0",
        "plotly>=5.15.0",
    ],
    python_requires=">=3.9",
    entry_points={
        "console_scripts": [
            "antigravity=main:main",
        ],
    },
)
