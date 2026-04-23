import modal
import os

app = modal.App("autostream-backend")

image = (
    modal.Image.debian_slim()
    .pip_install(
        "fastapi",
        "uvicorn",
        "openai",
        "python-dotenv",
        "pydantic",
        "langchain",
        "langgraph",
        "langsmith"
    )
    .add_local_dir(
        "backend",
        remote_path="/root/backend",
        copy=True
    )
)

@app.function(
    image=image,
    secrets=[
    modal.Secret.from_name("openrouter-secret"),
    modal.Secret.from_name("langsmith-secret"),
]
    
)
@modal.asgi_app()
def serve():
    import sys
    import os

    backend_path = "/root/backend"
    os.chdir(backend_path)

    if backend_path not in sys.path:
        sys.path.append(backend_path)

    from server import app as fastapi_app
    return fastapi_app