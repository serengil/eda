# built-in dependencies
import signal
from threading import Event

# 3rd party dependencies
from flask_kafka import FlaskKafka

# project dependencies
from dependencies.container import Variables

variables = Variables()

INTERRUPT_EVENT = Event()
MINS = 60000


bus = FlaskKafka(
    INTERRUPT_EVENT,
    bootstrap_servers=[variables.kafka_uri],
    group_id="magic",
    ssl_check_hostname=False,
    max_poll_interval_ms=15 * MINS,
    max_poll_records=5,
    api_version=(0, 10, 2),
    # api_version=(0, 11, 5),
)


def listen_kill_server(bus_obj):
    signal.signal(signal.SIGTERM, bus_obj.interrupted_process)
    signal.signal(signal.SIGINT, bus_obj.interrupted_process)
    signal.signal(signal.SIGQUIT, bus_obj.interrupted_process)
    signal.signal(signal.SIGHUP, bus_obj.interrupted_process)
