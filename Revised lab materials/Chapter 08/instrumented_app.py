import json
import re
import time
import uuid

from datetime import datetime, timezone

from flask import Flask, request

from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (
    ConsoleSpanExporter,
    SimpleSpanProcessor,
)
from opentelemetry.instrumentation.flask import (
    FlaskInstrumentor,
)


resource = Resource.create({
    "service.name": "orders-api-training"
})

provider = TracerProvider(resource=resource)

provider.add_span_processor(
    SimpleSpanProcessor(ConsoleSpanExporter())
)

trace.set_tracer_provider(provider)

tracer = trace.get_tracer(__name__)

app = Flask(__name__)

FlaskInstrumentor().instrument_app(app)

REQUEST_ID_PATTERN = re.compile(
    r"[A-Za-z0-9._-]{1,64}"
)


def emit(event, request_id, level="INFO", **fields):

    context = (
        trace.get_current_span()
        .get_span_context()
    )

    record = {
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(timespec="milliseconds"),
        "level": level,
        "service": "orders-api-training",
        "event": event,
        "request_id": request_id,
        **fields,
    }

    if context.is_valid:

        record["trace_id"] = (
            f"{context.trace_id:032x}"
        )

        record["span_id"] = (
            f"{context.span_id:016x}"
        )

    print(json.dumps(record), flush=True)


@app.post("/orders")
def create_order():

    supplied_id = request.headers.get(
        "X-Request-ID", ""
    )

    request_id = (
        supplied_id
        if REQUEST_ID_PATTERN.fullmatch(supplied_id)
        else f"req-{uuid.uuid4().hex}"
    )

    order_id = f"ORD-{uuid.uuid4().hex[:12]}"

    trace.get_current_span().set_attribute(
        "app.request_id", request_id
    )

    emit("order_received", request_id)

    with tracer.start_as_current_span(
        "simulated_database_operation"
    ) as span:

        span.set_attribute("app.order_id", order_id)

        time.sleep(0.02)

        emit(
            "simulated_database_completed",
            request_id,
            order_id=order_id,
        )

    with tracer.start_as_current_span(
        "simulated_notification_publish"
    ) as span:

        span.set_attribute("app.order_id", order_id)

        time.sleep(0.01)

        emit(
            "simulated_notification_published",
            request_id,
            order_id=order_id,
        )

    emit(
        "request_completed",
        request_id,
        status=201,
    )

    return {
        "order_id": order_id,
        "request_id": request_id,
        "simulation": True,
    }, 201, {
        "X-Request-ID": request_id
    }


if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=8081,
        debug=False,
    )
