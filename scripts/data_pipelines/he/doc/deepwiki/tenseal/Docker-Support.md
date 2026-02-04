# Docker Support

> **Relevant source files**
> * [.github/workflows/scripts/install_req_docker.sh](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/.github/workflows/scripts/install_req_docker.sh)
> * [CMakeLists.txt](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/CMakeLists.txt)
> * [README.md](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/README.md)
> * [docker-images/Dockerfile-py36](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/docker-images/Dockerfile-py36)
> * [docker-images/Dockerfile-py37](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/docker-images/Dockerfile-py37)
> * [docker-images/Dockerfile-py38](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/docker-images/Dockerfile-py38)

## Purpose and Scope

This document explains how to use Docker with TenSEAL, covering official Docker images, building custom images, and common Docker workflows. Docker provides a consistent environment for TenSEAL development and usage across different platforms. For information about building TenSEAL from source without Docker, see [Build System](/OpenMined/TenSEAL/4-build-system).

Sources: [README.md L117-L137](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/README.md#L117-L137)

## Official Docker Images

TenSEAL provides official Docker images on Docker Hub under the `openmined/tenseal` repository. These images come with TenSEAL pre-installed and ready to use.

### TenSEAL Docker Image Repository Structure

```mermaid
flowchart TD

subgraph TenSEAL_Docker_Hub_Repository ["TenSEAL_Docker_Hub_Repository"]
end

latest["openmined/tenseal:latest"]
dev["openmined/tenseal:dev"]
py36["openmined/tenseal:py36"]
py37["openmined/tenseal:py37"]
py38["openmined/tenseal:py38"]
master["Built from master branch"]

    latest --> py38
    dev --> master
```

The `latest` tag points to the image from the last stable release, while the `dev` tag points to an image built from the master branch. Images are available for Python 3.6, 3.7, and 3.8.

Sources: [README.md L117-L124](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/README.md#L117-L124)

## Using the Docker Images

The simplest way to get started with TenSEAL in Docker is to run the official image:

```
docker container run --interactive --tty openmined/tenseal
```

This starts an interactive shell with TenSEAL installed and ready to use.

### TenSEAL Docker Container Usage Workflow

```mermaid
sequenceDiagram
  participant User
  participant Docker
  participant Container

  User->Docker: docker run -it openmined/tenseal
  Docker->Container: Pull image if needed
  Container->User: Create and start container
  User->Container: Interactive bash shell
  User->Container: import tenseal as ts
  Note over Container: TenSEAL module ready
  Container-->User: ts.context(ts.SCHEME_TYPE.CKKS, ...)
```

Inside the container, you can use TenSEAL as you would in any Python environment, with all dependencies already installed and configured.

Sources: [README.md L121-L122](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/README.md#L121-L122)

## Building Custom Docker Images

The TenSEAL repository provides Dockerfiles for different Python versions in the `docker-images` directory. This is useful for development or testing custom modifications.

### TenSEAL Docker Build Process

```mermaid
flowchart TD

subgraph TenSEAL_Docker_Build ["TenSEAL_Docker_Build"]
end

dockerfile["docker-images/Dockerfile-py38"]
base["python:3.8-slim-buster"]
copy["COPY ./ ./TenSEAL"]
work["WORKDIR /TenSEAL"]
script["RUN install_req_docker.sh"]
env["ENV CC=clang CXX=clang++"]
install["RUN pip3 install ."]
entry["ENTRYPOINT ['/bin/bash']"]

    dockerfile --> base
    base --> copy
    copy --> work
    work --> script
    script --> env
    env --> install
    install --> entry
```

To build a custom image:

```
docker build -t tenseal -f docker-images/Dockerfile-py38 .
```

After building, run it with:

```
docker container run -it tenseal
```

Sources: [README.md L127-L137](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/README.md#L127-L137)

 [docker-images/Dockerfile-py38 L1-L16](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/docker-images/Dockerfile-py38#L1-L16)

## Docker Container Components

The TenSEAL Docker images are built with specific components to support homomorphic encryption operations:

```mermaid
flowchart TD

subgraph TenSEAL_Container_Components ["TenSEAL_Container_Components"]
end

python["Python Runtime (3.6/3.7/3.8)"]
build["Build Tools (clang, build-essential)"]
cmake["CMake 3.17.0"]
seal["Microsoft SEAL Library"]
cpp["TenSEAL C++ Core (_tenseal_cpp)"]
py["TenSEAL Python API (tenseal package)"]

    python --> build
    build --> cmake
    cmake --> seal
    seal --> cpp
    cpp --> py
```

Each Docker container includes the complete build environment needed to compile TenSEAL from source, including the Microsoft SEAL library for homomorphic encryption.

Sources: [docker-images/Dockerfile-py38 L1-L16](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/docker-images/Dockerfile-py38#L1-L16)

 [.github/workflows/scripts/install_req_docker.sh

1-20](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/.github/workflows/scripts/install_req_docker.sh#L1-L20)

 [CMakeLists.txt L1-L23](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/CMakeLists.txt#L1-L23)

## Docker Installation Script

The `install_req_docker.sh` script prepares the Docker environment for building TenSEAL:

```mermaid
flowchart TD

subgraph Installation_Script_Flow ["Installation_Script_Flow"]
end

apt["apt install (Dev tools & compilers)"]
compiler["Set CC=clang, CXX=clang++"]
cmake["Install CMake 3.17.0"]
pip["pip install requirements_dev.txt"]
tools["Install setuptools, wheel, etc."]

    apt --> compiler
    compiler --> cmake
    cmake --> pip
    pip --> tools
```

This script installs all necessary system and Python dependencies required to build TenSEAL from source within the Docker container.

Sources: [.github/workflows/scripts/install_req_docker.sh

1-20](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/.github/workflows/scripts/install_req_docker.sh#L1-L20)

## Common Docker Workflows

### Interactive Development with TenSEAL Docker

```mermaid
flowchart TD

subgraph TenSEAL_Docker_Workflows ["TenSEAL_Docker_Workflows"]
end

run["docker run command"]
repl["Python REPL with TenSEAL"]
jupyter["Jupyter notebooks"]
scripts["Python scripts using TenSEAL"]

    run --> repl
    run --> jupyter
    run --> scripts
```

Example commands:

```
# Interactive Python shell with TenSEAL
docker container run -it openmined/tenseal python -c "import tenseal as ts; print(ts.__version__)"

# Mount current directory to /workspace for file access
docker container run -it -v $(pwd):/workspace openmined/tenseal

# Run a specific script
docker container run -v $(pwd):/workspace openmined/tenseal python /workspace/your_script.py

# Run Jupyter with TenSEAL
docker container run -p 8888:8888 -v $(pwd):/workspace openmined/tenseal \
  bash -c "pip install jupyter && cd /workspace && jupyter notebook --ip=0.0.0.0 --allow-root"
```

Sources: [README.md L117-L137](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/README.md#L117-L137)

## Docker Image Variants

TenSEAL provides Dockerfiles for different Python versions:

```mermaid
flowchart TD

subgraph TenSEAL_Dockerfile_Variants ["TenSEAL_Dockerfile_Variants"]
end

py36["docker-images/Dockerfile-py36"]
base36["FROM python:3.6-slim-buster"]
script["RUN install_req_docker.sh"]
ts36["TenSEAL with Python 3.6"]
py37["docker-images/Dockerfile-py37"]
base37["FROM python:3.7-slim-buster"]
ts37["TenSEAL with Python 3.7"]
py38["docker-images/Dockerfile-py38"]
base38["FROM python:3.8-slim-buster"]
ts38["TenSEAL with Python 3.8"]

    py36 --> base36
    base36 --> script
    script --> ts36
    py37 --> base37
    base37 --> script
    script --> ts37
    py38 --> base38
    base38 --> script
    script --> ts38
```

All Dockerfiles follow the same pattern but use different Python base images. Each Dockerfile:

1. Starts from Python slim-buster base
2. Copies TenSEAL repository into container
3. Runs the installation script
4. Sets clang as the compiler
5. Installs TenSEAL from source
6. Sets bash as the entrypoint

Sources: [docker-images/Dockerfile-py36 L1-L16](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/docker-images/Dockerfile-py36#L1-L16)

 [docker-images/Dockerfile-py37 L1-L16](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/docker-images/Dockerfile-py37#L1-L16)

 [docker-images/Dockerfile-py38 L1-L16](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/docker-images/Dockerfile-py38#L1-L16)

## Troubleshooting

### Common Issues

1. **Memory Issues**: Building TenSEAL inside Docker requires significant memory. If the build fails, increase Docker's memory allocation in your Docker Desktop settings.
2. **Volume Mounting**: When sharing files with the container, use the `-v` flag:

```
docker container run -it -v $(pwd):/workspace openmined/tenseal
```

1. **Permission Issues**: If you encounter permission problems when mounting volumes, specify your user ID:

```
docker container run -it -v $(pwd):/workspace -u $(id -u):$(id -g) openmined/tenseal
```

1. **Build Failures**: If the build fails inside Docker, check the logs for specific errors. The most common issues are related to memory limitations or missing dependencies.

Sources: [README.md L117-L137](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/README.md#L117-L137)