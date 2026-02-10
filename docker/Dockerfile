# Custom Code Interpreter Dockerfile - uses Debian-based image for reliable pip/SSL
# The default crewai_tools image uses Alpine which can fail on pip install
FROM python:3.12-slim

# Set working directory
WORKDIR /workspace

# No pre-installed packages - libraries are installed per-execution when needed
# This avoids build-time pip failures that occur with Alpine
