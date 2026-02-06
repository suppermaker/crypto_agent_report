FROM g3802uy544rkwsi5ia.xuanyuan.run/pytorch/pytorch:2.6.0-cuda12.4-cudnn9-devel

# 设置工作目录
WORKDIR /dp

# 添加用户本地 bin 到 PATH（消除 pip 警告）
ENV PATH="/root/.local/bin:${PATH}"

# 配置 pip 镜像源加速 + 超时和重试设置
RUN pip config set global.index-url https://mirrors.aliyun.com/pypi/simple/ \
    && pip config set install.trusted-host mirrors.aliyun.com \
    && pip config set global.timeout 300 \
    && pip config set global.retries 5

# 复制依赖配置文件
COPY pyproject.docker.toml /dp/pyproject.toml

# 安装依赖（从 pyproject.toml 读取）
RUN pip install --no-cache-dir toml \
    && python -c "import toml; c=toml.load('/dp/pyproject.toml'); deps=c.get('project',{}).get('dependencies',[]); print('\\n'.join(deps))" > /tmp/requirements.txt \
    && pip install --no-cache-dir -r /tmp/requirements.txt

# 复制项目代码 (skills 目录已包含在内)
COPY . /dp

# 设置启动命令，使沙箱容器保持运行
CMD ["tail", "-f", "/dev/null"]