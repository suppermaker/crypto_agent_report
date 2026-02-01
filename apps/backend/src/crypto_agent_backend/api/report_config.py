import os
from fastapi.responses import  Response, FileResponse
from fastapi.staticfiles import StaticFiles


##-------------静态文件目录-------begin
script_path = os.path.abspath(__file__)
script_dir = os.path.dirname(script_path)
STATIC_DIR = os.path.join(script_dir, "../../../../../static/report_agent_static")

##-------------静态文件目录-------end
class ForceDownloadStaticFiles(StaticFiles):
    async def get_response(self, path: str, scope) -> Response:
        # 获取原始文件响应
        response = await super().get_response(path, scope)
        if isinstance(response, FileResponse):
            filename = os.path.basename(path)
            response.headers["Content-Disposition"] = f"attachment; filename={filename}"
        
        return response