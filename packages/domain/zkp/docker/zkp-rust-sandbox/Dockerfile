# ZKP Rust Sandbox for Daytona
# 基于 Debian，预装 Rust 工具链和 arkworks 依赖

FROM docker.io/debian:bookworm-slim

# 创建用户（Daytona 要求非 root 用户）
RUN groupadd -g 1000 daytona && useradd -u 1000 -g daytona -m -d /home/daytona daytona

# 安装基础依赖
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    curl \
    ca-certificates \
    build-essential \
    pkg-config \
    libssl-dev \
    git \
    && rm -rf /var/lib/apt/lists/*

# 切换到 daytona 用户
USER daytona
WORKDIR /home/daytona

# 安装 Rust 工具链
RUN curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y --default-toolchain stable

# 设置 Rust 环境变量
ENV PATH="/home/daytona/.cargo/bin:${PATH}"

# 创建预热项目，预编译 arkworks 依赖（加速后续编译）
RUN mkdir -p /home/daytona/zkp_warmup/src && \
    echo 'fn main() { println!("ZKP Rust Sandbox Ready!"); }' > /home/daytona/zkp_warmup/src/main.rs

# 创建 Cargo.toml，与运行时保持一致
COPY --chown=daytona:daytona Cargo.toml /home/daytona/zkp_warmup/Cargo.toml

# 预编译依赖（这会花费一些时间，但镜像构建后执行会很快）
RUN cd /home/daytona/zkp_warmup && cargo build --release && cargo clean -p zkp_warmup

# 创建工作目录
RUN mkdir -p /home/daytona/skills /tmp/zkp_rust

WORKDIR /home/daytona

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD rustc --version || exit 1
