from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from agent.react_agent import ReactAgent
from fastapi.middleware.cors import CORSMiddleware
import json

app = FastAPI()
last_chunk=("")
agent = ReactAgent()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_methods=["*"],
    allow_headers=["*"],
)
@app.post("/chat")
async def chat(data: dict):
    prompt = data.get("prompt")
    
    def generate():
        # 假设 agent.execute_stream 能返回带状态的数据
        # 如果不能修改底层，我们可以在这里做简单的逻辑判断
        for chunk in agent.execute_stream(prompt):
            # 💡 逻辑点：你可以根据 chunk 是否包含特定前缀（如 "Thought:"）来标记
            # 这里我们假设 chunk 是最终拼凑的完整内容
            last_chunk=chunk
            yield f"data: {json.dumps({'content': last_chunk, 'status': 'processing'})}\n\n"
        
        # 可以在执行结束后发送一个结束标识
        yield f"data: {json.dumps({'content': last_chunk, 'status': 'done'})}\n\n"
            
    return StreamingResponse(generate(), media_type="text/event-stream")
if __name__ == "__main__":
    import uvicorn
    # 打印一条日志，确认代码运行到了这里
    print("🚀 FastAPI 服务启动中，正在监听 8000 端口...")
    uvicorn.run(app, host="0.0.0.0", port=8000)