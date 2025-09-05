# mock_api/server.py
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import uvicorn
from typing import Any, Dict, List, Tuple
import asyncio
import sqlite3
import json
import re
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import os

DB_NAME = "mock_api.db"
app = FastAPI(title="Mock API Server")

# In-memory compiled routes: [(method, regex, param_names, status, response_template)]
compiled_routes: List[Tuple[str, re.Pattern, List[str], int, Dict[str, Any]]] = []


def load_endpoints_from_db():
    """Load APIs and endpoints from SQLite and compile regex matchers."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute("""
        SELECT e.method, a.base_url, e.path, e.status, e.response
        FROM endpoints e
        JOIN apis a ON e.api_id = a.id
    """)
    rows = c.fetchall()
    conn.close()

    compiled_routes.clear()

    for method, base_url, path, status, response_json in rows:
        # Convert {param} in path → regex groups
        full_path = base_url.rstrip("/") + path
        regex_pattern = re.sub(r"{(\w+)}", r"(?P<\1>[^/]+)", full_path)
        regex = re.compile("^" + regex_pattern.lstrip("/") + "$")

        try:
            response_template = json.loads(response_json)
        except json.JSONDecodeError:
            response_template = {"message": response_json}

        param_names = re.findall(r"{(\w+)}", path)
        compiled_routes.append((method.upper(), regex, param_names, status, response_template))

    print(f"✅ Loaded {len(compiled_routes)} mock endpoints from DB.")


def render_response(template: Any, params: Dict[str, str]) -> Any:
    """Recursively substitute {param} placeholders in a response dict."""
    if isinstance(template, str):
        for k, v in params.items():
            template = template.replace("{" + k + "}", v)
        return template
    elif isinstance(template, dict):
        return {k: render_response(v, params) for k, v in template.items()}
    elif isinstance(template, list):
        return [render_response(v, params) for v in template]
    else:
        return template


@app.api_route("/{full_path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def catch_all(request: Request, full_path: str):
    """Catch-all route that matches requests against DB-defined mock endpoints."""
    method = request.method.upper()

    # Try to parse body
    body = None
    try:
        body = await request.json()
    except Exception:
        try:
            body_raw = await request.body()
            body = body_raw.decode() if body_raw else None
        except Exception:
            body = None

    print(f"[REQUEST] {method} /{full_path} | Query: {dict(request.query_params)} | Body: {body}")

    # Match against compiled routes
    for m, regex, param_names, status, response_template in compiled_routes:
        if m == method:
            match = regex.match(full_path)
            if match:
                params = match.groupdict()
                rendered = render_response(response_template, params)
                return JSONResponse(status_code=status, content=rendered)

    return JSONResponse(
        status_code=404,
        content={"error": f"No mock configured for {method} /{full_path}"}
    )


# --- File Watcher for Hot Reload ---
class DBChangeHandler(FileSystemEventHandler):
    def on_modified(self, event):
        if event.src_path.endswith(DB_NAME):
            print("🔄 Detected DB change, reloading endpoints...")
            load_endpoints_from_db()


def start_watcher():
    event_handler = DBChangeHandler()
    observer = Observer()
    observer.schedule(event_handler, path=os.path.dirname(DB_NAME) or ".", recursive=False)
    observer.start()
    return observer


async def start_server(host: str = "127.0.0.1", port: int = 3000):
    """Launch the mock API server programmatically."""
    load_endpoints_from_db()  # Load at startup
    observer = start_watcher()  # Start DB file watcher
    try:
        config = uvicorn.Config(app, host=host, port=port, log_level="info")
        server = uvicorn.Server(config)
        await server.serve()
    finally:
        observer.stop()
        observer.join()


if __name__ == "__main__":
    asyncio.run(start_server())
