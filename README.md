# 使用uv进行环境管理
在终端执行环境配置：
```
pip install uv
uv sync 
uv pip install -e .
```
# 运行前准备阶段

参照.env.example的内容设置 .env

并将需要索引的代码仓库clone到项目的/workspace/repo目录下

在终端运行脚本：
```
python scripts/models_download.py
```
```
bash scripts/build_index.sh 
```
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
然后部署并上传OpenWebUI Pipeline，设置好后端url即可使用。

# SubAgent开发集成说明
## 代码提交方式
请Fork本项目进行开发，完成开发与集成测试后以PR方式提交回本仓库。
## 开发与集成
新增细分领域agent需在src/agents目录下单开一个包（文件夹）。

包内需要包含一个名为graph.py的文件，在其中实例化你的新subgraph，并将类实例变量命名为agent。

subgraph实例化时需传入name参数，名称应能准确描述你agent的功能。具体示例可参照src/agents/mpc_agent包。

本项目提供的注册机制将自动处理集成你的subgraph，并创建路由分支。
