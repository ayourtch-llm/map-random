#!/usr/bin/env python3
import subprocess, json

proc = subprocess.Popen(
    ['./target/release/mcp-random'],
    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
)

msgs = [
    {'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'test','version':'1.0'}}},
    {'jsonrpc':'2.0','method':'notifications/initialized'},
    {'jsonrpc':'2.0','id':2,'method':'tools/list','params':{}},
    {'jsonrpc':'2.0','id':3,'method':'tools/call','params':{'name':'random_integer','arguments':{'min':1,'max':6}}},
    {'jsonrpc':'2.0','id':4,'method':'tools/call','params':{'name':'random_string','arguments':{'length':12,'charset':'hex'}}},
    {'jsonrpc':'2.0','id':5,'method':'tools/call','params':{'name':'random_uuid','arguments':{}}},
    {'jsonrpc':'2.0','id':6,'method':'tools/call','params':{'name':'random_float','arguments':{'distribution':'normal','mean':100,'std_dev':15,'count':5}}},
    {'jsonrpc':'2.0','id':7,'method':'tools/call','params':{'name':'random_sample','arguments':{'distribution':'bernoulli','p':0.7,'count':10}}},
    {'jsonrpc':'2.0','id':8,'method':'tools/call','params':{'name':'random_sample','arguments':{'distribution':'poisson','lambda':4.0,'count':5}}},
    {'jsonrpc':'2.0','id':9,'method':'tools/call','params':{'name':'random_choice','arguments':{'items':['red','green','blue','yellow'],'count':3}}},
    {'jsonrpc':'2.0','id':10,'method':'tools/call','params':{'name':'random_bytes','arguments':{'num_bytes':32,'encoding':'base64'}}},
    {'jsonrpc':'2.0','id':11,'method':'tools/call','params':{'name':'random_sample','arguments':{'distribution':'binomial','n':20,'p':0.5,'count':5}}},
    {'jsonrpc':'2.0','id':12,'method':'tools/call','params':{'name':'random_sample','arguments':{'distribution':'exponential','lambda':0.5}}},
    {'jsonrpc':'2.0','id':13,'method':'tools/call','params':{'name':'random_sample','arguments':{'distribution':'log_normal','mean':0,'std_dev':1,'count':3}}},
]

stdin_data = '\n'.join(json.dumps(m) for m in msgs) + '\n'
out, err = proc.communicate(input=stdin_data, timeout=5)

for line in out.strip().split('\n'):
    obj = json.loads(line)
    i = obj.get('id', '?')
    r = obj.get('result', {})
    if 'tools' in r:
        print(f'[{i}] tools: {[t["name"] for t in r["tools"]]}')
    elif 'content' in r:
        t = r['content'][0]['text']
        # compact multiline JSON
        t = t.replace('\n', ' ').replace('  ', '')
        print(f'[{i}] {t[:120]}')
    elif 'serverInfo' in r:
        print(f'[{i}] init OK: {r["serverInfo"]["name"]}')
