ARG PYTHON_VERSION="3.12.2"
ARG DEBIAN_VERSION="bullseye"

FROM python:${PYTHON_VERSION}-${DEBIAN_VERSION} AS base

COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

WORKDIR /app
COPY . /app

