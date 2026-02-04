FROM docker.io/debian:trixie-slim

ARG OPENCODE_VERSION=v1.1.44

RUN groupadd -g 1001 coder && useradd -u 1001 -g coder -m -d /home/coder coder && \
    mkdir /app && \
    chown -R coder:coder /app

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    ca-certificates \
    curl \
    git \
    clang \
    clangd \
    make \
    cmake \
    pkg-config \
    python3 \
    tini \
    && rm -rf /var/lib/apt/lists/*

RUN curl -fsSL "https://github.com/anomalyco/opencode/releases/download/${OPENCODE_VERSION}/opencode-linux-x64.tar.gz" -o opencode.tar.gz && \
    tar -xzf opencode.tar.gz -C /usr/local/bin && \
    rm opencode.tar.gz && \
    chmod +x /usr/local/bin/opencode

USER coder

RUN opencode --version

WORKDIR /app

RUN git clone https://gitcode.com/openHiTLS/openhitls.git

WORKDIR /app/openhitls

COPY --chown=coder:coder . /app/openhitls/
COPY --chown=coder:coder <<EOF /app/openhitls/.clangd
CompileFlags:
  CompilationDatabase: build/
EOF

RUN rm -rf build && mkdir -p build && cd build && \
    python3 ../configure.py --enable hitls_bsl hitls_crypto hitls_tls hitls_pki hitls_auth --lib_type static --bits=64 --system=linux && \
    cmake -DCMAKE_EXPORT_COMPILE_COMMANDS=1 -DCMAKE_C_COMPILER=clang -DCMAKE_CXX_COMPILER=clang++ .. && \
    make -j$(nproc)
    
EXPOSE 4096

ENTRYPOINT ["/usr/bin/tini", "--", "opencode", "serve", "--hostname", "0.0.0.0", "--port", "4096"]
