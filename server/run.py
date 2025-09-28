"""
Fashion & Clothes Shop - Flask application runner
"""

import os
from server.app import create_app
from server.config import config_by_name

# Get the environment from environment variable (default to production)
config_name = os.environ.get("FLASK_ENV", "production")

# Create the Flask application using the factory
app = create_app(config_name)

if __name__ == "__main__":
    # Development: run with built-in Flask server
    if config_name == "development":
        app.run(debug=True, host="0.0.0.0", port=5000)
    else:
        # Production: run with a WSGI server (e.g., Gunicorn, uWSGI)
        app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
