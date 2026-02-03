FROM daytonaio/sandbox:0.5.0-slim

WORKDIR /home/daytona

ENV PATH="/home/daytona/.local/bin:${PATH}"
ENV LC_ALL=C.UTF-8
ENV LANG=C.UTF-8

# pip 源加速（完全离线可删）
RUN pip config set global.index-url https://mirrors.aliyun.com/pypi/simple/ \
    && pip config set install.trusted-host mirrors.aliyun.com

# 安装编译依赖（需要 root；若你要完全离线，需要 internal base 镜像）
USER root
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential binutils libc6-dev \
    flex bison m4 \
    libgmp-dev libssl-dev \
    python3-dev \
    ca-certificates \
    wget \
 && rm -rf /var/lib/apt/lists/*
USER daytona

# COPY 时设为 daytona 拥有，避免写 config.log 权限问题
COPY --chown=daytona:daytona workspace/repo/charm-dev /home/daytona/charm
COPY --chown=daytona:daytona packages/domain/abe/docker/pbc-0.5.14.tar.gz /home/daytona/pbc-0.5.14.tar.gz

# 用户目录 prefix（PBC 装这里；Charm 用 --user 也会装到这里）
ENV PREFIX="/home/daytona/.local"
ENV CPATH="/home/daytona/.local/include"
ENV LIBRARY_PATH="/home/daytona/.local/lib"
ENV LD_LIBRARY_PATH="/home/daytona/.local/lib"
ENV PKG_CONFIG_PATH="/home/daytona/.local/lib/pkgconfig"

# 编译安装 PBC（用户态安装，不写 /usr/local）
RUN set -eux; \
    tar xzf /home/daytona/pbc-0.5.14.tar.gz -C /home/daytona; \
    cd /home/daytona/pbc-0.5.14; \
    ./configure --prefix="${PREFIX}" LDFLAGS="-lgmp"; \
    make -j"$(nproc)"; \
    make install; \
    cd /home/daytona; \
    rm -rf /home/daytona/pbc-0.5.14 /home/daytona/pbc-0.5.14.tar.gz; \
    test -f "${PREFIX}/include/pbc/pbc.h"

# 编译 Charm（构建） + 用 pip --user 安装（避免写 /usr/local/site-packages）
RUN set -eux; \
    cd /home/daytona/charm; \
    CPPFLAGS="-I${PREFIX}/include" LDFLAGS="-L${PREFIX}/lib" PREFIX="${PREFIX}" bash ./configure.sh --prefix="${PREFIX}" || \
    CPPFLAGS="-I${PREFIX}/include" LDFLAGS="-L${PREFIX}/lib" PREFIX="${PREFIX}" bash ./configure.sh; \
    make -j"$(nproc)"; \
    python3 -m pip install --no-cache-dir --no-deps --user .

# （可选）在线安装 pyparsing（会联网）
RUN python3 -m pip install --no-cache-dir --user -U pyparsing

EXPOSE 9002

ENTRYPOINT []
CMD ["tail", "-f", "/dev/null"]
