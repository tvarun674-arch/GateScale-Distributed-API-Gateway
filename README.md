# GateScale-Distributed-API-Gateway


Dispatch requests across upstream handlers with per-client token buckets, round-robin selection and temporary removal of failing handlers.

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
