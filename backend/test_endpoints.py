import requests

endpoints_to_test = [
    ('GET', 'http://localhost:8000/health', None),
    ('POST', 'http://localhost:8000/projects/scan', {'path': '.'}),
    ('GET', 'http://localhost:8000/memory/summary', None),
    ('GET', 'http://localhost:8000/repo/summaries', None),
    ('POST', 'http://localhost:8000/workspace/validate', {'diffs': []}),
    ('POST', 'http://localhost:8000/graph/build', {'path': '.'}),
    ('POST', 'http://localhost:8000/workflow/stream_run', {'task': {'type': 'test'}}),
    ('GET', 'http://localhost:8000/search', None),
]

print("Endpoint Status Check\n" + "="*60)
for method, url, payload in endpoints_to_test:
    endpoint_name = url.replace('http://localhost:8000/', '')
    try:
        if method == 'GET':
            r = requests.get(url, timeout=3)
        else:
            r = requests.post(url, json=payload, timeout=3)
        status_str = "✓" if r.status_code < 400 else "✗"
        print(f"{status_str} {method:6s} {endpoint_name:40s} {r.status_code}")
    except Exception as e:
        print(f"✗ {method:6s} {endpoint_name:40s} ERROR: {str(e)[:20]}")

print("="*60)
