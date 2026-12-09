def main() -> None:
    import uvicorn

    print("Depth Anything demo: open http://127.0.0.1:8000 in your browser")
    uvicorn.run("dept_anything.server:app", host="127.0.0.1", port=8000)
