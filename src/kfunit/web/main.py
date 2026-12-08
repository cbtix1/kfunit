import argparse
import threading
import os
from flask import Flask
from kfunit.web.blueprint import api, view
from kfunit.web.app import app

flask = Flask(__name__, static_folder="static", static_url_path="/static")
flask.register_blueprint(view)
flask.register_blueprint(api)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Run the KF unit Flask server.")
    parser.add_argument("--host", default="0.0.0.0", help="Host IP to bind to (default: 0.0.0.0)")
    parser.add_argument("--port", type=int, default=5000, help="Port to bind to (default: 5000)")
    parser.add_argument("--debug", action="store_true", help="Enable Flask debug mode")
    args = parser.parse_args()

    # This part makes sure when debugger reloaded main, context is not created twice:
    if not args.debug or os.environ.get("WERKZEUG_RUN_MAIN") == "true":
        threading.Thread(target=app.run, daemon=True).start()

        print("Starting Flask server...")
        print(f"1. Running Flask server at http://{args.host}:{args.port}")

    flask.run(debug=args.debug, host=args.host, port=args.port)
