FROM python:3.11-slim

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
        bedtools \
        procps \
        ca-certificates \
 && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir \
        pandas==2.2.2 \
        numpy==1.26.4 \
        matplotlib==3.8.4 \
        seaborn==0.13.2 \
        scikit-learn==1.4.2 \
        jupyter==1.0.0 \
        nbconvert==7.16.4

WORKDIR /work
CMD ["/bin/bash"]
