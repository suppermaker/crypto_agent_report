# 沙箱测试环境配置说明

## 概述

代码生成系统已启用沙箱测试功能。生成代码后，系统会自动在沙箱环境中执行代码并返回结果。

## 沙箱服务器要求

系统需要本地运行 Python 沙箱服务器，默认监听以下端口：
- `5010`
- `5011`
- `5012`

## 沙箱服务器接口规范

沙箱服务器需要提供一个 HTTP POST 接口：

**端点**: `http://localhost:{port}/exec`

**请求格式**:
- Method: POST
- Content-Type: text/plain
- Body: Python 代码字符串

**响应格式** (JSON):
```json
{
    "output": "标准输出内容",
    "error": "错误信息（如果执行失败，成功则为空字符串）",
    "stack_trace": "完整堆栈跟踪（如果发生错误，成功则为空字符串）"
}
```

## 启动沙箱服务器

### 方式1: 使用简单的 Flask 服务器（示例）

创建一个 `sandbox_server.py` 文件：

```python
from flask import Flask, request, jsonify
import subprocess
import sys
import traceback
from io import StringIO

app = Flask(__name__)

@app.route('/exec', methods=['POST'])
def execute_code():
    code = request.data.decode('utf-8')
    
    # 捕获标准输出和错误
    stdout_capture = StringIO()
    stderr_capture = StringIO()
    
    try:
        # 执行代码
        exec(compile(code, '<string>', 'exec'), {
            '__builtins__': __builtins__,
            'print': lambda *args, **kwargs: print(*args, file=stdout_capture, **kwargs)
        })
        
        output = stdout_capture.getvalue()
        error = ""
        stack_trace = ""
        
    except Exception as e:
        output = stdout_capture.getvalue()
        error = str(e)
        stack_trace = traceback.format_exc()
    
    return jsonify({
        "output": output,
        "error": error,
        "stack_trace": stack_trace
    })

if __name__ == '__main__':
    import sys
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 5010
    app.run(host='0.0.0.0', port=port, debug=False)
```

启动多个服务器实例（在不同终端）：
```bash
python sandbox_server.py 5010
python sandbox_server.py 5011
python sandbox_server.py 5012
```

### 方式2: 使用 Docker 容器（推荐，更安全）

创建 `Dockerfile`:
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY sandbox_server.py .

RUN pip install flask

EXPOSE 5010 5011 5012

CMD ["python", "sandbox_server.py", "5010"]
```

启动容器：
```bash
docker build -t abe-sandbox .
docker run -d -p 5010:5010 abe-sandbox
docker run -d -p 5011:5011 abe-sandbox
docker run -d -p 5012:5012 abe-sandbox
```

## 验证沙箱服务器

测试服务器是否正常运行：

```bash
curl -X POST http://localhost:5010/exec \
  -H "Content-Type: text/plain" \
  -d "print('Hello, Sandbox!')"
```

预期响应：
```json
{
    "output": "Hello, Sandbox!\n",
    "error": "",
    "stack_trace": ""
}
```

## 配置自定义端口

如果需要使用不同的端口，可以在 `coding/tools.py` 中修改：

```python
sync_run_python_interpreter(state, ports=[你的端口1, 你的端口2, 你的端口3])
```

## 安全注意事项

⚠️ **重要**: 沙箱服务器会执行任意 Python 代码，请确保：

1. 仅在受信任的网络环境中运行
2. 使用容器或虚拟机隔离环境
3. 限制网络访问（仅允许 localhost）
4. 设置资源限制（CPU、内存、执行时间）
5. 定期更新和监控服务器

## 故障排查

### 问题：工具调用失败
- 检查沙箱服务器是否正在运行
- 验证端口是否正确（5010, 5011, 5012）
- 检查防火墙设置

### 问题：代码执行超时
- 增加服务器的超时设置
- 检查代码是否有无限循环

### 问题：导入错误
- 确保沙箱环境中安装了所需的 Python 包
- 考虑使用虚拟环境或容器来管理依赖

## 禁用沙箱测试

如果不需要沙箱测试，可以修改 `coding/prompts.py` 中的 `TASK_INSTRUECTION`，恢复为直接生成代码的模式。

