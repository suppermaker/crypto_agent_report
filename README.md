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