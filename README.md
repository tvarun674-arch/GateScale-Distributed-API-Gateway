# GateScale-Distributed-API-Gateway


Dispatch requests across upstream handlers with per-client token buckets, round-robin selection and temporary removal of failing handlers.

## Traffic routing

Send requests to two local replicas. Each client starts with ten tokens and recovers one per second. A failed replica pauses for five seconds.

Start with Python 3.11 or later. No third-party packages are required.

```sh
python server.py
```

Open [the dashboard](http://127.0.0.1:8080) and select **Dispatch batch**. Set PORT to run multiple projects on separate ports. Each submission calls the same API as this example.

```sh
curl -X POST http://127.0.0.1:8080/api/run -H 'Content-Type: application/json' -d '{"client": "storefront", "requests": "12", "offline": "none"}'
```

All fields are required strings. Invalid bodies return 400, oversized requests 413, unsupported media types 415 and operation validation errors 422. GET /health checks liveness. GET /metrics reports process-local operation counts and last latency, including queue time. Rejected counts cover operation failures after parsing.

## Container and verification

```sh
docker build -t gatescale .
docker run --rm -p 127.0.0.1:8080:8080 -v gatescale-data:/data gatescale
python -m unittest -v
python -m doctest -v examples.txt
```

The container runs as UID 10001. CI runs both suites, builds the image and checks its HTTP endpoint. Integration tests use a temporary working directory.

## Operating limits

This single-process console serializes operations. Keep the unauthenticated interface on localhost and use synthetic data. Add identity, access controls and a production HTTP server before exposing it to other users. Runtime changes reset on restart.

## Run the examples and tests

Python 3.11+ with the standard library. From the repository root run

```sh
python -m doctest -v examples.txt
```

## Example session

```pycon
>>> from gateway import *
>>> now = 0
>>> g = Gateway([str.upper, str.lower], burst=1, clock=lambda: now)
>>> g.dispatch("a", "Hi")
(200, 'HI')
>>> g.dispatch("a", "Hi")
(429, 'Rate limited')
>>> now = 1
>>> g.dispatch("a", "Hi")
(200, 'hi')
>>> def offline(x):
...     raise TimeoutError()
...
>>> g = Gateway([offline])
>>> g.dispatch("a", "Hi")
(502, 'Upstream failed')
>>> g.dispatch("b", "Hi")
(503, 'No available upstream')
```

## Design and limits

The gateway uses callable adapters in one process. Rate limits are local. No automatic replay occurs after an upstream failure.

This standalone engineering demo runs without a Salesforce org.
