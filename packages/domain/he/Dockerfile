FROM daytonaio/sandbox:0.5.0-slim

# ==========================================
# 第一阶段：环境准备与编译
# ==========================================
USER root

# 1. 配置阿里云源 (加速下载)
RUN sed -i 's/deb.debian.org/mirrors.aliyun.com/g' /etc/apt/sources.list.d/debian.sources 2>/dev/null \
    || sed -i 's/deb.debian.org/mirrors.aliyun.com/g' /etc/apt/sources.list

# 2. 安装编译工具链
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    cmake \
    git \
    libgmp-dev \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

# 3. [核心修改] 编译安装 SEAL-Python
# 逻辑变更：直接在 SEAL-Python 内部递归下载 SEAL 源码并原地编译
WORKDIR /tmp
RUN git clone https://github.com/Huelse/SEAL-Python.git \
    && cd SEAL-Python \
    # 3.1 递归下载子模块 (获取内置的 SEAL 源码)
    && git submodule update --init --recursive \
    # 3.2 进入子模块目录，手动编译 SEAL C++ 库
    && cd SEAL \
    && cmake -S . -B build -DSEAL_USE_MSGSL=OFF -DSEAL_USE_ZLIB=OFF -DSEAL_BUILD_SEAL_C=ON \
    && cmake --build build -j$(nproc) \
    # 3.3 回到上级目录，执行 Python 绑定安装 (此时它能找到 build/lib 了)
    && cd .. \
    && pip install . \
    # 3.4 清理垃圾
    && cd .. && rm -rf SEAL-Python

# ==========================================
# 第二阶段：用户环境配置
# ==========================================
USER daytona
WORKDIR /home/daytona
ENV PATH="/home/daytona/.local/bin:${PATH}"

# 复制项目文件
COPY packages/domain/he/pyproject.toml /home/daytona/pyproject.toml
COPY packages/domain/he /home/daytona/packages/domain/he
COPY packages/domain/he/skills /home/daytona/skills

# 配置 pip 源
RUN pip config set global.index-url https://mirrors.aliyun.com/pypi/simple/ \
    && pip config set install.trusted-host mirrors.aliyun.com

# 安装依赖
RUN pip install --no-cache-dir toml \
    && python -c "import toml; \
    c=toml.load('/home/daytona/pyproject.toml'); \
    deps=[d for d in c.get('project',{}).get('dependencies',[]) if not d.startswith('crypto-agent')]; \
    print('\\n'.join(deps))" > /tmp/requirements.txt \
    && pip install --no-cache-dir -v -r /tmp/requirements.txt

CMD ["tail", "-f", "/dev/null"]