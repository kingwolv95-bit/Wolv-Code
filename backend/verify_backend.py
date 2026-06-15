import requests, time, json
base='http://localhost:8000'
outs=[]
print('Starting backend verification script')
# GET /health
try:
    t0=time.time()
    r=requests.get(base+'/health', timeout=10)
    dt=time.time()-t0
    outs.append({'name':'GET /health','status':r.status_code,'body':r.text,'duration':dt})
    print('GET /health', r.status_code, r.text)
except Exception as e:
    outs.append({'name':'GET /health','error':str(e)})
    print('GET /health ERROR', e)

# POST /workflow/state_run
payload={'task':'echo hello'}
try:
    t0=time.time()
    r=requests.post(base+'/workflow/state_run', json=payload, timeout=30)
    dt=time.time()-t0
    outs.append({'name':'POST /workflow/state_run','status':r.status_code,'body':r.text,'duration':dt})
    print('POST /workflow/state_run', r.status_code, 'duration', dt)
    print(r.text[:2000])
    try:
        jr=r.json()
    except:
        jr=None
except Exception as e:
    outs.append({'name':'POST /workflow/state_run','error':str(e)})
    jr=None
    print('POST /workflow/state_run ERROR', e)

# try to extract run_id
run_id=None
if isinstance(jr, dict):
    run_id = jr.get('run_id') or jr.get('id') or jr.get('runId')
print('Detected run_id =', run_id)

# POST /workflow/stream_run (streaming) - attempt streaming for up to 15s
try:
    print('POST /workflow/stream_run (streaming)')
    r=requests.post(base+'/workflow/stream_run', json=payload, stream=True, timeout=60)
    outs.append({'name':'POST /workflow/stream_run','status':r.status_code})
    first=None
    events=[]
    start=time.time()
    for i,line in enumerate(r.iter_lines(decode_unicode=True)):
        if not line: continue
        # strip data: prefix
        text=line
        if text.startswith('data:'):
            text=text[len('data:'):].strip()
        events.append(text)
        if first is None:
            first=text
        print('EVENT', i, text)
        if time.time()-start>12 or i>=20:
            break
    outs[-1]['events']=events
except Exception as e:
    outs.append({'name':'POST /workflow/stream_run','error':str(e)})
    print('POST /workflow/stream_run ERROR', e)

# If we have run_id, check GET /workflow/status
if run_id:
    try:
        t0=time.time()
        r=requests.get(base+f'/workflow/status?run_id={run_id}', timeout=10)
        dt=time.time()-t0
        outs.append({'name':'GET /workflow/status','status':r.status_code,'body':r.text,'duration':dt})
        print('GET /workflow/status', r.status_code)
        print(r.text[:2000])
    except Exception as e:
        outs.append({'name':'GET /workflow/status','error':str(e)})
        print('GET /workflow/status ERROR', e)
else:
    print('No run_id to check /workflow/status')

# POST /graph/build
try:
    t0=time.time()
    r=requests.post(base+'/graph/build', json={}, timeout=60)
    dt=time.time()-t0
    outs.append({'name':'POST /graph/build','status':r.status_code,'body':r.text,'duration':dt})
    print('POST /graph/build', r.status_code)
    print(r.text[:2000])
except Exception as e:
    outs.append({'name':'POST /graph/build','error':str(e)})
    print('POST /graph/build ERROR', e)

# GET /projects/summary
try:
    r=requests.get(base+'/projects/summary', timeout=10)
    outs.append({'name':'GET /projects/summary','status':r.status_code,'body':r.text})
    print('GET /projects/summary', r.status_code)
    print(r.text[:2000])
except Exception as e:
    outs.append({'name':'GET /projects/summary','error':str(e)})
    print('GET /projects/summary ERROR', e)

# GET /repo/summaries
try:
    r=requests.get(base+'/repo/summaries', timeout=10)
    outs.append({'name':'GET /repo/summaries','status':r.status_code,'body':r.text})
    print('GET /repo/summaries', r.status_code)
    print(r.text[:2000])
except Exception as e:
    outs.append({'name':'GET /repo/summaries','error':str(e)})
    print('GET /repo/summaries ERROR', e)

# GET /search?q=test
try:
    r=requests.get(base+'/search?q=test', timeout=10)
    outs.append({'name':'GET /search','status':r.status_code,'body':r.text})
    print('GET /search', r.status_code)
    print(r.text[:2000])
except Exception as e:
    outs.append({'name':'GET /search','error':str(e)})
    print('GET /search ERROR', e)

# Write results file
try:
    with open('backend_verification_output.json','w',encoding='utf8') as f:
        json.dump(outs,f,indent=2)
    print('Wrote backend_verification_output.json')
except Exception as e:
    print('Failed to write output file', e)
