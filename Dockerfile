# Dockerfile for the DATASCI 350 final project.
# ---------------------------------------------------------------------
# 1. Base image
# ---------------------------------------------------------------------

FROM ubuntu:24.04

# ---------------------------------------------------------------------
# 2. Environment and shell
# ---------------------------------------------------------------------

ENV DEBIAN_FRONTEND=noninteractive


SHELL ["/bin/bash", "-c"]

# ---------------------------------------------------------------------
# 3. System packages
# ---------------------------------------------------------------------

RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    wget \
    git \
    python3.12 \
    python3.12-venv \
    python3-pip && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

# ---------------------------------------------------------------------
# 4. Quarto
# ---------------------------------------------------------------------

RUN ARCH=$(dpkg --print-architecture) && \
    wget -q "https://github.com/quarto-dev/quarto-cli/releases/download/v1.10.18/quarto-1.10.18-linux-${ARCH}.deb" && \
    apt-get update && \
    apt-get install -y --no-install-recommends ./quarto-1.10.18-linux-${ARCH}.deb && \
    rm quarto-1.10.18-linux-${ARCH}.deb && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

# ---------------------------------------------------------------------
# 5. Python environment
# ---------------------------------------------------------------------

RUN python3 -m venv /opt/venv

ENV PATH="/opt/venv/bin:$PATH"

COPY requirements.txt /project/requirements.txt
RUN pip install --no-cache-dir -r /project/requirements.txt

# ---------------------------------------------------------------------
# 6. Project files
# ---------------------------------------------------------------------

WORKDIR /project

COPY . /project

# ---------------------------------------------------------------------
# 7. Default command
# ---------------------------------------------------------------------

ENV QUARTO_PYTHON=/opt/venv/bin/python
CMD ["bash", "-c", "quarto render report.qmd && mkdir -p output && cp -a report.html output/ && echo 'Rendered report is in output/report.html'"]
