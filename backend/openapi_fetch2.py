import requests
r=requests.get('http://localhost:8000/openapi.json', timeout=10)
print('status', r.status_code)
print(r.text[:2000])
open('openapi.json','w',encoding='utf8').write(r.text)
