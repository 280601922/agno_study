"""Entrypoint for running the AgentOS application."""

from agno_study.agentos.os_app import serve


def main() -> None:
    serve(reload=False)


if __name__ == "__main__":
    main()
