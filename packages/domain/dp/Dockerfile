# 使用 daytonaio 提供的沙箱镜像作为基础镜像
# 注意：需要先通过 docker load -i daytona-sandbox.tar 加载镜像
FROM daytonaio/sandbox:0.5.0-slim

# 设置工作目录
WORKDIR /home/daytona

# 添加用户本地 bin 到 PATH（消除 pip 警告）
ENV PATH="/home/daytona/.local/bin:${PATH}"

# 复制领域智能体的 pyproject.toml 文件和代码
COPY packages/domain/dp/pyproject3.toml /home/daytona/pyproject.toml
COPY packages/domain/dp /home/daytona/packages/domain/dp

# 复制 skills 目录到容器中
COPY packages/domain/dp/skills /home/daytona/skills

# 配置 pip 镜像源加速（使用阿里云镜像）
RUN pip config set global.index-url https://mirrors.aliyun.com/pypi/simple/ \
    && pip config set install.trusted-host mirrors.aliyun.com

# 安装依赖（从 pyproject.toml 读取）
RUN pip install --no-cache-dir toml \
    && python -c "import toml; c=toml.load('/home/daytona/pyproject.toml'); deps=c.get('project',{}).get('dependencies',[]); print('\\n'.join(deps))" > /tmp/requirements.txt \
    && pip install --no-cache-dir -r /tmp/requirements.txt


# 暴露端口（如果有 FastAPI 服务的话）
EXPOSE 9001

# 设置启动命令，使沙箱容器保持运行
CMD ["tail", "-f", "/dev/null"]