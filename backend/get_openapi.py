import requests
r=requests.get('http://localhost:8000/openapi.json', timeout=10)
print('status', r.status_code)
open('openapi.json','wb').write(r.content)
print('wrote openapi.json')
