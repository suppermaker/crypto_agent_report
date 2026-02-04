FROM docker.io/debian:trixie-slim

ARG OPENCODE_VERSION=v1.1.44

RUN groupadd -g 1001 coder && useradd -u 1001 -g coder -m -d /home/coder coder && \
    mkdir /app && \
    chown -R coder:coder /app

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    curl \
    ca-certificates \
    tar \
    gzip \
    git \
    tini \
    && rm -rf /var/lib/apt/lists/*

RUN curl -fsSL "https://github.com/anomalyco/opencode/releases/download/${OPENCODE_VERSION}/opencode-linux-x64.tar.gz" -o opencode.tar.gz && \
    tar -xzf opencode.tar.gz -C /usr/local/bin && \
    rm opencode.tar.gz && \
    chmod +x /usr/local/bin/opencode

USER coder

ENV DOT_SAGE=/tmp/sage

RUN opencode --version

WORKDIR /home/coder

RUN mkdir -p /home/coder/miniforge3

RUN --mount=type=cache,target=/home/coder/miniforge3/pkgs,uid=1001,gid=1001 \
    curl -fsSL "https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-$(uname -s)-$(uname -m).sh" -o Miniforge3.sh && \
    bash Miniforge3.sh -b -u -p /home/coder/miniforge3 && \
    rm Miniforge3.sh && \
    /home/coder/miniforge3/bin/mamba install -n base python=3.12 sage -y

ENV PATH=/home/coder/miniforge3/bin:$PATH

RUN --mount=type=cache,target=/home/coder/.cache/pip,uid=1001,gid=1001 \
    pip install cryptographic_estimators

WORKDIR /app

RUN git clone https://github.com/malb/lattice-estimator

COPY --chown=coder:coder . /app/

EXPOSE 4096

ENTRYPOINT ["/usr/bin/tini", "--", "opencode", "serve", "--hostname", "0.0.0.0", "--port", "4096"]
