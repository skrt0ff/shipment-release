"""Shipment Batches: calculation and read-only HTTP API."""
import json
from urllib.parse import parse_qs

def plan(items, capacity):
    if not 0 <= items <= 2**63-1 or not 1 <= capacity <= 2**63-1:
        raise ValueError("outside supported range")
    full, remainder = divmod(items, capacity)
    return dict(cartons=full+bool(remainder), full=full, remainder=remainder)

def application(env, respond):
    path = env["PATH_INFO"]
    if env["REQUEST_METHOD"] != "GET":
        code, result = "405 Method Not Allowed", {"error":"GET required"}
    elif path == "/health":
        code, result = "200 OK", {"status":"ok"}
    elif path != "/plan":
        code, result = "404 Not Found", {"error":"unknown route"}
    else:
        try:
            q = parse_qs(env["QUERY_STRING"], strict_parsing=True, keep_blank_values=True, max_num_fields=2)
            if set(q) != {"items","capacity"} or any(len(v)!=1 or not v[0].isascii() or not v[0].isdigit() or len(v[0])>19 for v in q.values()):
                raise ValueError()
            result = plan(int(q['items'][0]),int(q['capacity'][0]))
            code = "200 OK"
        except ValueError:
            code, result = "400 Bad Request", {"error":"items and capacity must be valid integers"}
    body=json.dumps(result).encode()
    respond(code,[("Content-Type","application/json"),("Content-Length",str(len(body)))])
    return [body]
