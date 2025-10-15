"""
Setup script for Smart Event Management System
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="smart-event-management",
    version="1.0.0",
    author="DBMS Project Team",
    author_email="team@university.edu",
    description="A database-driven application for managing university events with AI recommendations",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/your-repo/smart-event-management",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Education",
        "Topic :: Education",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
    ],
    python_requires=">=3.8",
    install_requires=[
        "Flask==2.3.3",
        "Flask-CORS==4.0.0",
        "Flask-Mail==0.9.1",
        "mysql-connector-python==8.1.0",
        "python-dotenv==1.0.0",
        "pandas==2.1.1",
        "numpy==1.24.3",
        "scikit-learn==1.3.0",
        "requests==2.31.0",
        "gunicorn==21.2.0",
        "schedule==1.2.0",
    ],
    extras_require={
        "dev": [
            "pytest==7.4.0",
            "pytest-cov==4.1.0",
            "black==23.7.0",
            "flake8==6.0.0",
            "mypy==1.5.1",
        ],
    },
    entry_points={
        "console_scripts": [
            "smart-event-scheduler=backend.scheduler:main",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["*.sql", "*.html", "*.css", "*.js"],
    },
)




