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

check-deps:
    #!/bin/bash
    for dir in packages/* apps/*; do
      # 检查是否是目录，且该目录下包含 pyproject.toml (避免检查空文件夹或无关文件)
      if [ -d "$dir" ] && [ -f "$dir/pyproject.toml" ]; then
        echo "------------------------------------------------"
        echo "Checking $dir..."
        uv run --directory "$dir" deptry .
        
        # 检查上一个命令是否失败 (可选)
        if [ $? -ne 0 ]; then
            echo "❌ Failure in $dir"
            # exit 1 # 遇到错误立即停止
        fi
      fi
    done