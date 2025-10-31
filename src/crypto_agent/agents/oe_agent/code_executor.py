"""
Code Execution Server for OE Agent
Port: 5013
"""
import sys
import io
import traceback
from contextlib import redirect_stdout, redirect_stderr
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import uvicorn

app = FastAPI(title="OE Agent Code Executor", description="Code execution service for oe_agent on port 5013")


@app.post("/exec")
async def execute_code(request: Request):
    """
    Execute Python code and return results

    Request body: Raw Python code string
    Response: JSON with output, error, and stack_trace fields
    """
    try:
        # Get code from request body
        code = await request.body()
        code_str = code.decode('utf-8')

        # Prepare output capture
        stdout_buffer = io.StringIO()
        stderr_buffer = io.StringIO()

        # Create execution namespace
        exec_namespace = {
            '__name__': '__main__',
            '__builtins__': __builtins__,
        }

        # Execute code with output redirection
        with redirect_stdout(stdout_buffer), redirect_stderr(stderr_buffer):
            try:
                exec(code_str, exec_namespace)
                output = stdout_buffer.getvalue()
                error = stderr_buffer.getvalue()

                return JSONResponse(content={
                    "output": output,
                    "error": error if error else "",
                    "stack_trace": ""
                })
            except Exception as e:
                # Capture execution error
                error_msg = str(e)
                stack_trace = traceback.format_exc()
                output = stdout_buffer.getvalue()

                return JSONResponse(content={
                    "output": output,
                    "error": error_msg,
                    "stack_trace": stack_trace
                })

    except Exception as e:
        # Capture server error
        return JSONResponse(
            status_code=500,
            content={
                "output": "",
                "error": f"Server error: {str(e)}",
                "stack_trace": traceback.format_exc()
            }
        )


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "port": 5013, "service": "oe_agent_executor"}


if __name__ == "__main__":
    print("=" * 60)
    print("Starting OE Agent Code Execution Server")
    print("Port: 5013")
    print("=" * 60)
    uvicorn.run(app, host="0.0.0.0", port=5013)
