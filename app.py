from flask import Flask, jsonify, send_from_directory, request
from pathlib import Path
import os
import sys
import argparse
import socket
import logging

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

app = Flask(__name__)

# Configure JSON responses to ensure consistent content type and encoding
app.config['JSONIFY_PRETTYPRINT_REGULAR'] = False
app.config['JSON_SORT_KEYS'] = False


@app.route("/")
def serve_smoke_test():
    """
    Serve the smoke-test HTML file to verify UI rendering without static folder dependencies.
    """
    base_dir = Path(__file__).resolve().parent
    filename = "test_index.html"
    file_path = base_dir / filename
    if not file_path.is_file():
        return (
            "<h1>Smoke test file not found</h1>"
            "<p>Please ensure <code>test_index.html</code> exists in the application directory.</p>",
            404,
        )
    return send_from_directory(base_dir, filename)


@app.route("/api/health")
def health_check():
    """
    Health check endpoint for automated monitoring.
    Returns a simple JSON indicating service status.
    """
    return jsonify({"status": "ok"}), 200


def find_free_port():
    """
    Find a free port on localhost by binding to port 0.
    """
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("", 0))
        return s.getsockname()[1]


def parse_cli_args():
    """
    Parse command line arguments for host and port configuration.
    """
    parser = argparse.ArgumentParser(description="Run the Carpool Flask backend server.")
    parser.add_argument(
        "--host",
        type=str,
        default="0.0.0.0",
        help="Host IP address to bind the server (default: 0.0.0.0)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=None,
        help="Port number to bind the server (default: environment variable or random free port)",
    )
    args, unknown = parser.parse_known_args()
    return args.host, args.port


def configure_logging():
    """
    Configure logging for the Flask app and server startup.
    """
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
    )
    # Reduce werkzeug logging verbosity to INFO
    logging.getLogger("werkzeug").setLevel(logging.INFO)


if __name__ == "__main__":
    configure_logging()
    host, port = parse_cli_args()

    # Environment variables take precedence if port not specified via CLI
    env_port = os.getenv("PREVIEW_SERVER_PORT") or os.getenv("PORT")
    if port is None:
        if env_port:
            try:
                port = int(env_port)
            except ValueError:
                logging.warning(
                    f"Invalid port value in environment variable: {env_port}. Falling back to random free port."
                )
                port = find_free_port()
        else:
            port = find_free_port()

    logging.info(f"Starting Carpool Flask backend server on {host}:{port}")
    # Critical: debug=False to avoid multiprocessing semaphore leaks
    app.run(host=host, port=port, debug=False)