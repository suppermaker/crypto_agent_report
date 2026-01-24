default: help

help:
    @just --list

# 使用项目模板创建新的 Agent
create-new-agent domain:
    #!/bin/bash
    uv run copier copy \
        --data 'default_agent_domain={{lowercase(trim(domain))}}' \
        --vcs-ref main \
        https://gitee.com/xdnss/domain-agent-template.git \
        {{justfile_directory()}}/packages/domain/{{lowercase(trim(domain))}}
    echo "项目创建完成！"