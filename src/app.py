from dotenv import load_dotenv

# load environment variables from .env
load_dotenv()

# pylint: disable=wrong-import-position
from flask import Flask
from flask_cors import CORS

from modules.core.routes import blueprint
from modules.core.bus import bus, listen_kill_server

from dependencies.variables import Variables
from dependencies.container import Container


def create_app():
    app = Flask(__name__)
    CORS(app)

    # dependency injection
    variables = Variables()
    blueprint.variables = variables
    blueprint.container = Container(variables=variables)

    app.register_blueprint(blueprint)
    blueprint.container.logger.info("blueprint registered")

    bus.run()
    # listen_kill_server(bus) # causes issues in docker
    blueprint.container.logger.info("bus started")

    return app
