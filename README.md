# 使用uv进行环境管理
在项目根目录终端执行环境配置：
```
pip install uv
uv sync 
uv pip install -e .
```
激活uv环境:
```
source ./venv/bin/activate
```

# 运行前准备阶段

参照`.env.example`的内容设置 `.env`

在终端执行脚本：
```
bash scripts/repo_clone.sh 
```
需要索引的代码仓库会clone到项目的`/workspace/repo`目录

```
python scripts/models_download.py
```
下载需要使用的模型，模型文件会下载到项目的`/workspace/model_cache`目录
```
bash scripts/build_index.sh 
```
对仓库进行索引，索引文件会保存到项目的`/workspace/model_cache`目录
# 选择前端并运行项目
## 使用langgraph studio前端
终端运行：
```
langgraph dev
```
## 使用openWebUI作为对话前端
终端运行：
```
python backend/server.py 
```
然后部署OpenWebUI Pipeline并在Pipeline配置页面上传`backend/openwebui_pipeline.py`，设置好`backend/server.py`对应的后端url即可使用。

具体部署方式可参考OpenWebUI官方文档。

# SubAgent开发集成说明
## 开发与集成
新增细分领域agent需在`src/crypto_agent/agents`目录下单开一个包（文件夹），并满足以下约定：

1. 子包内必须包含名为 `graph.py` 的文件，并在其中导出命名为 `agent` 的实例；如有额外的简介或能力集合，可分别通过 `description`（字符串）与 `capabilities`（由 `{"coding"}`, `{"research"}` 等组成的集合）在同一模块中导出。
2. 子包目录名会作为注册器中的 agent 名称，请确保目录名准确描述能力或领域，必要时同步更新使用文档。

具体示例可参照 `src/crypto_agent/mpc_agent` 包。本项目提供的注册机制会基于目录与导出自动完成注册并建立路由分支，其余子包内容可按需组织。

最后，你需要手动更新`scripts/repo_clone.sh`脚本，在其中添加对你需要索引的代码仓库的clone操作。

完成以上步骤后，可运行 `python scripts/agent_metadata.py <agent_name>` 查看并校验新代理导出的名称、描述与能力集合，确保元数据符合预期。
## 代码提交方式
请Fork本项目进行开发，完成开发与集成测试后以PR方式提交回本仓库。
## 需要讨论的事项
如果开发集成过程中遇到以下几种情况，请先与主仓维护者沟通讨论：

1. 需要添加/更新项目依赖。
2. 需要贡献通用工具组件到`toolkits`包。
3. 需要增加/修改你的子包和`scripts/repo_clone.sh`脚本以外的组件功能以支持某些特性。
