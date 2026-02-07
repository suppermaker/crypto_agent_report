FROM docker.io/debian:trixie-slim

ARG OPENCODE_VERSION=v1.1.44

# 先复制 bun 可执行文件（root 用户下操作，避免后续权限问题）
COPY --from=docker.io/oven/bun:1 /usr/local/bin/bun /usr/local/bin/bun
RUN ln -s /usr/local/bin/bun /usr/local/bin/bunx

# 1. root 用户下创建用户和目录（避免后续目录权限问题）
RUN groupadd -g 1001 coder && \
    useradd -u 1001 -g coder -m -d /home/coder coder && \
    mkdir /app && \
    chown -R coder:coder /app

# 2. root 用户下安装所有系统依赖（包括 CLAASP 所需的 git、build-essential，新增的依赖）
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    curl \
    ca-certificates \
    git \
    build-essential \
    tini \
    pandoc \
    tar \
    gzip && \
    rm -rf /var/lib/apt/lists/*

# 3. 安装 opencode
RUN curl -fsSL "https://github.com/anomalyco/opencode/releases/download/${OPENCODE_VERSION}/opencode-linux-x64.tar.gz" -o opencode.tar.gz && \
    tar -xzf opencode.tar.gz -C /usr/local/bin && \
    rm opencode.tar.gz && \
    chmod +x /usr/local/bin/opencode

# 4. 切换到 coder 用户（后续所有操作均使用普通用户，符合安全规范）
USER coder

# 5. 配置工作目录并创建 Miniforge3 目录
WORKDIR /home/coder
RUN mkdir -p /home/coder/miniforge3

# 6. 安装 Miniforge3 并配置 Python 3.12 + sage（带缓存，提升构建速度）
RUN --mount=type=cache,target=/home/coder/miniforge3/pkgs,uid=1001,gid=1001 \
    curl -fsSL "https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-$(uname -s)-$(uname -m).sh" -o Miniforge3.sh && \
    bash Miniforge3.sh -b -u -p /home/coder/miniforge3 && \
    rm Miniforge3.sh && \
    /home/coder/miniforge3/bin/mamba install -n base python=3.12 sage -y

# 7. 提前设置 PATH 环境变量（让后续步骤能找到 mamba/pip，关联正确的 Python 环境）
ENV PATH=/home/coder/miniforge3/bin:$PATH

# 8. 安装 CLAASP 库（修复：提前加载 PATH，使用 coder 用户的 pip 安装，避免权限问题）
RUN git clone https://github.com/Crypto-TII/claasp.git /tmp/claasp && \
    cd /tmp/claasp && \
    pip install . && \
    cd / && \
    rm -rf /tmp/claasp

# 9. 安装 cryptographic_estimators 库
RUN --mount=type=cache,target=/home/coder/.cache/pip,uid=1001,gid=1001 \
    pip install cryptographic_estimators

# 10. 克隆 lattice-estimator 库
RUN git clone https://github.com/malb/lattice-estimator

# 11. 配置容器工作目录并复制应用依赖文件（需确保构建目录下有 package.json 和 bun.lock）
WORKDIR /app
COPY --chown=coder:coder package.json bun.lock /app/

# 12. 安装 bun 依赖（带缓存，--frozen-lockfile 保证依赖版本一致）
RUN --mount=type=cache,uid=1001,gid=1001,target=/home/coder/.bun/install/cache \
    bun install --frozen-lockfile

# 13. 检查 opencode 和 pandoc 版本
RUN opencode --version
RUN pandoc --version

# 14. 复制应用代码到容器中
COPY --chown=coder:coder . /app/

# 15. 配置容器入口点（使用 tini 管理进程，保证容器优雅退出）
ENTRYPOINT ["/usr/bin/tini", "--", "opencode", "serve"]
