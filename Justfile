set dotenv-load := true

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

# 使用 deptry 检查所有子包的依赖项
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

# 管理黑名单 Agent 列表
blacklist-agents:
    #!/usr/bin/env -S uv run python
    import fileinput, os, sys, pathlib, questionary, rich; from importlib.metadata import entry_points
    env_path = pathlib.Path("{{justfile_directory()}}") / ".env"
    if not env_path.exists(): env_path.touch()
    cb = set(filter(None, map(str.strip, os.getenv("BLACKLISTED_AGENTS", "").split(","))))
    ags = {ep.name for ep in entry_points().select(group="crypto_agent.domain")}
    qs = questionary.Style([("selected", "fg:red bg:yellow bold")])
    cs = questionary.checkbox("Blacklist", choices=[questionary.Choice(name, checked=name in cb) for name in ags], style=qs).ask()
    if cs is None: sys.exit(0)
    not_found = [True]
    for l in fileinput.input(str(env_path), inplace=True, encoding="utf-8"):
        if l.startswith("BLACKLISTED_AGENTS="): print(f"BLACKLISTED_AGENTS={','.join(cs)}"); not_found.clear()
        else: print(l, end="")
    if not_found:
        with env_path.open("a", encoding="utf-8") as f: f.write(f"\nBLACKLISTED_AGENTS={','.join(cs)}\n")
    rich.print(f"{','.join(f'[red on yellow] {a} [/]' for a in cs)} 已被列入黑名单。")
