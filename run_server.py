import os
import sys
import uvicorn

if __name__ == "__main__":
    # Ensure current directory is in sys.path
    curr_dir = os.path.dirname(os.path.abspath(__file__))
    if curr_dir not in sys.path:
        sys.path.insert(0, curr_dir)
        
    port = int(os.environ.get("PORT", 8000))
    is_prod = os.environ.get("ENVIRONMENT", "").lower() == "production"
    
    print("\n=======================================================")
    print("[*] CYBERSHIELD ENTERPRISE FASTAPI ENGINE (v7.0)")
    print("=======================================================")
    print(f">> Environment:    {'PRODUCTION' if is_prod else 'DEVELOPMENT'}")
    print(f">> Listening on:   http://0.0.0.0:{port}")
    print(f">> Live Dashboard: http://127.0.0.1:{port}/dashboard")
    print(f">> Swagger Docs:   http://127.0.0.1:{port}/docs")
    print(f">> Health Check:   http://127.0.0.1:{port}/health")
    print("=======================================================\n")
    
    uvicorn.run(
        "backend.main:app",
        host="0.0.0.0",
        port=port,
        reload=not is_prod,
        access_log=True
    )
