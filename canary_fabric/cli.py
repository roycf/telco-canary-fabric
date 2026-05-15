import argparse

import uvicorn

from canary_fabric.config import settings


def main() -> None:
    parser = argparse.ArgumentParser(description="Telco Canary Fabric control plane")
    parser.add_argument("--host", default=settings.host)
    parser.add_argument("--port", type=int, default=settings.port)
    parser.add_argument("--reload", action="store_true")
    args = parser.parse_args()
    uvicorn.run(
        "canary_fabric.api.app:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
    )


if __name__ == "__main__":
    main()
