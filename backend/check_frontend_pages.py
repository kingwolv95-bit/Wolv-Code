import requests

pages = [
    'http://localhost:3001/',
    'http://localhost:3001/dashboard',
    'http://localhost:3001/workflow',
    'http://localhost:3001/chat',
    'http://localhost:3001/projects',
    'http://localhost:3001/workspace',
    'http://localhost:3001/observability',
    'http://localhost:3001/models',
    'http://localhost:3001/streaming',
]

print('Frontend Pages Load Test (post-disable)')
print('='*60)
for page in pages:
    try:
        r = requests.get(page, timeout=5)
        status = '✓' if r.status_code == 200 else f'✗ {r.status_code}'
        page_name = page.replace('http://localhost:3001', '').replace('/', '') or 'home'
        print(f'{status}  {page_name:20s}  {len(r.text):6d} bytes')
    except Exception as e:
        print(f'✗ {page:40s} ERROR: {str(e)[:30]}')
print('='*60)
