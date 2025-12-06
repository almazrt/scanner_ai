from setuptools import setup, find_packages

setup(
    name="scanner-ai-agent",
    version="0.1.0",
    description="AI Agent for processing files through the Scanner API",
    author="Scanner Team",
    packages=find_packages(),
    install_requires=[
        "langchain==0.3.0",
        "langchain-community==0.3.0",
        "langchain-core==0.3.0",
        "langchain-ollama==0.1.0",
        "python-dotenv==1.0.0",
        "httpx==0.25.0",
        "requests==2.31.0",
    ],
    python_requires=">=3.8",
    entry_points={
        "console_scripts": [
            "scanner-ai-agent=main:main",
        ],
    },
)