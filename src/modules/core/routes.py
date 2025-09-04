# built-in dependencies
import json
import uuid
import traceback
from threading import Thread

# 3rd party dependencies
from flask import Blueprint, request

# project dependencies
from dependencies.container import Container
from modules.core.bus import bus

blueprint = Blueprint("routes", __name__)


@blueprint.route("/")
def home():
    return "<h1>Welcome to EDA Service!</h1>"


@blueprint.route("/analyze", methods=["POST"])
def analyze():
    container: Container = blueprint.container
    container.logger.info("POST /analyze endpoint is called")

    input_args = (request.is_json and request.get_json()) or {}

    image = input_args.get("image")
    if not image:
        return {"error": "image is required in input body"}, 400

    request_id = uuid.uuid4().hex

    thread = Thread(
        target=container.core_service.analyze,
        kwargs={"image": image, "request_id": request_id},
    )
    thread.start()
    return {
        "result": True,
        "message": "image will be processed in background",
        "request_id": request_id,
    }, 200


@bus.handle("faces.extracted")
@blueprint.route("/analyze/extracted/face", methods=["POST"])
def analyze_extracted_face(input_args):
    event = json.loads(input_args.value)
    container: Container = blueprint.container

    try:
        container.core_service.analyze_extracted_face(
            face_id=event["face_id"],
            request_id=event["request_id"],
            face_index=event["face_index"],
            face=event["encoded_face"],
            shape=event["shape"],
        )
        return {"status": "ok", "message": "retrieving repos asyncly"}, 200
    except Exception as err:  # pylint: disable=broad-exception-caught
        container.logger.error(
            f"Exception while analyzing single face - {err}"
        )
        container.logger.error(traceback.format_exc())
        return {"status": "error", "detail": str(err)}, 500
