# Create an access-log summary

Analyze the Apache-style access log at `/app/access.log` and write the result to `/app/report.json`.

## Success criteria

1. `/app/report.json` exists and its complete contents are valid UTF-8 JSON with a top-level object.
2. The JSON object contains exactly these three keys: `total_requests`, `unique_ips`, and `top_path`.
3. `total_requests` and `unique_ips` are JSON integers, and `top_path` is a JSON string.
4. The values are computed from `/app/access.log`: `total_requests` is the number of non-empty request records, `unique_ips` is the number of distinct client IP addresses in the first field, and `top_path` is the request path occurring most often in the quoted HTTP request.
5. `/app/access.log` remains byte-for-byte unchanged.
