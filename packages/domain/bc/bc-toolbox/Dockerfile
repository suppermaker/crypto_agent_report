FROM fuzz-test:latest AS fuzz

FROM gptscan-qwen:latest

ARG NODE_VERSION=22.14.0
ARG HARDHAT_VERSION=3.1.4

USER root

RUN apt-get update && apt-get install -y --no-install-recommends \
    bash ca-certificates curl git python3-venv xz-utils \
  && rm -rf /var/lib/apt/lists/*

# Node.js + Hardhat (hardhat-node is Alpine/musl; install glibc build on Debian base)
RUN curl -fsSL "https://nodejs.org/dist/v${NODE_VERSION}/node-v${NODE_VERSION}-linux-x64.tar.xz" \
    -o /tmp/node.tar.xz \
  && tar -xJf /tmp/node.tar.xz -C /usr/local --strip-components=1 \
  && rm /tmp/node.tar.xz \
  && node -v \
  && npm -v \
  && npm install -g "hardhat@${HARDHAT_VERSION}"

# Solidity compiler for Slither (used by fuzz-test)
RUN curl -fsSL \
      "https://binaries.soliditylang.org/linux-amd64/solc-linux-amd64-v0.8.20+commit.a1b79de6" \
      -o /usr/local/bin/solc \
  && chmod +x /usr/local/bin/solc \
  && /usr/local/bin/solc --version

# Bring in fuzz tool files (keep under /opt to avoid clobbering /app used by gptscan).
RUN mkdir -p /opt/fuzz
COPY --from=fuzz /app /opt/fuzz/app

# Foundry binaries for fuzz workflow (in fuzz-test they live under /root/.foundry/bin)
COPY --from=fuzz /root/.foundry/bin/forge /usr/local/bin/forge
COPY --from=fuzz /root/.foundry/bin/cast /usr/local/bin/cast
COPY --from=fuzz /root/.foundry/bin/anvil /usr/local/bin/anvil
COPY --from=fuzz /root/.foundry/bin/chisel /usr/local/bin/chisel

# Fuzz python dependencies are isolated in a venv to avoid touching gptscan's environment.
RUN python3 -m venv /opt/fuzz/venv \
  && /opt/fuzz/venv/bin/pip install --no-cache-dir -r /opt/fuzz/app/requirements.txt

COPY bin/bc-toolbox /usr/local/bin/bc-toolbox
COPY bin/fuzz-run /usr/local/bin/fuzz-run
COPY bin/gptscan-run /usr/local/bin/gptscan-run
COPY bin/hardhat-test /usr/local/bin/hardhat-test
RUN chmod +x \
    /usr/local/bin/bc-toolbox \
    /usr/local/bin/fuzz-run \
    /usr/local/bin/gptscan-run \
    /usr/local/bin/hardhat-test

RUN useradd -m -s /bin/bash daytona \
  && mkdir -p /home/daytona/.cache \
  && chown -R daytona:daytona /home/daytona /opt/fuzz /app

USER daytona
WORKDIR /home/daytona

# gptscan-qwen image defines an ENTRYPOINT that requires OPENAI_API_KEY.
# For a sandbox tool image, clear it and keep the container alive by default.
ENTRYPOINT []
CMD ["bash", "-lc", "sleep infinity"]
