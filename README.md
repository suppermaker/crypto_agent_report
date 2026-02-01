<div align="center">
  <img src="static/xuanzhi.webp" alt="logo" width="100" height="auto" />
  <br/>
  <h1>玄知-密码大模型</h1>
</div>

## 项目开发环境配置

### uv 的安装

参考 [uv 官方文档](https://docs.astral.sh/uv/getting-started/installation)

在项目根目录终端执行：

```
uv sync --all-extras
```

激活虚拟环境:

```
source .venv/bin/activate
```

### 配置环境变量

参照 `.env.example` 的内容设置 `.env`

### 代码仓库克隆与索引

在终端执行脚本：
```
bash scripts/repo_clone.sh 
```

需要索引的代码仓库会clone到项目的`/workspace/repo`目录

```
bash scripts/build_index.sh 
```

对仓库进行索引，索引文件会保存到项目的`/workspace/model_cache`目录

## 使用 LangSmith Studio 运行

终端运行：
```
langgraph dev --allow-blocking
```

## 使用 Open WebUI 作为对话前端

终端运行：

```
uv run backend-start
```

Open WebUI 部署/配置方式可参考 [Wiki](https://gitee.com/xdnss/CryptoAgent/wikis/%E7%8E%84%E7%9F%A5v3/%E8%BF%90%E8%A1%8C%20Open%20WebUI)。

## 子智能体开发集成说明

参考 [Wiki](https://gitee.com/xdnss/CryptoAgent/wikis/%E7%8E%84%E7%9F%A5v3/%E9%A2%86%E5%9F%9FAgent%E9%9B%86%E6%88%90%E6%8C%87%E5%8D%97)。