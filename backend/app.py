from __future__ import annotations
import os, sqlite3, time, random
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock
from typing import Literal
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

BASE = Path(__file__).parent
DB = BASE / 'thermal.db'
LOCK = Lock()
K12, K23 = 35.0, 25.0
KIE = [50.0, 40.0, 30.0]
Q = [1200.0, 800.0, 600.0]
MAX_TEMP = 35.0
last_recorded = 0.0

def connect():
    c=sqlite3.connect(DB, timeout=5); c.row_factory=sqlite3.Row; return c
with connect() as c:
    c.execute('''CREATE TABLE IF NOT EXISTS samples(id INTEGER PRIMARY KEY, ts TEXT, t1 REAL,t2 REAL,t3 REAL,te REAL, source TEXT, heaters TEXT, q1 REAL,q2 REAL,q3 REAL, model1 REAL,model2 REAL,model3 REAL)''')
    c.execute('''CREATE TABLE IF NOT EXISTS experiments(id INTEGER PRIMARY KEY, ts TEXT, name TEXT, params TEXT, result TEXT)''')

app=FastAPI(title='Smart Thermal House API', version='1.0.0')
app.add_middleware(CORSMiddleware, allow_origins=['http://localhost:5173','http://127.0.0.1:5173'], allow_methods=['*'], allow_headers=['*'])
DEMO=os.getenv('DEMO_MODE','true').lower()=='true'
state={'rooms':[20.0,19.0,18.0], 'outside':5.0, 'source':'demo' if DEMO else 'kutilmoqda', 'updated':None, 'setpoints':[23.0,22.0,21.0], 'enabled':True, 'heaters':[False]*3}

def steady(te, q=Q, k12=K12, k23=K23, kie=KIE):
    a=[[k12+kie[0],-k12,0],[-k12,k12+k23+kie[1],-k23],[0,-k23,k23+kie[2]]]
    b=[q[0]+kie[0]*te,q[1]+kie[1]*te,q[2]+kie[2]*te]
    # Gaussian elimination with partial pivoting
    m=[a[i][:]+[b[i]] for i in range(3)]
    for col in range(3):
        p=max(range(col,3),key=lambda r:abs(m[r][col]))
        if abs(m[p][col])<1e-12: raise ValueError('Singulyar model matritsasi')
        m[col],m[p]=m[p],m[col]; d=m[col][col]
        m[col]=[x/d for x in m[col]]
        for r in range(3):
            if r!=col:
                f=m[r][col]; m[r]=[m[r][j]-f*m[col][j] for j in range(4)]
    x=[m[i][3] for i in range(3)]
    residual=[sum(a[i][j]*x[j] for j in range(3))-b[i] for i in range(3)]
    return x, sum(v*v for v in residual)**0.5

def control():
    fresh=state['updated'] is not None and time.time()-state['updated']<30
    safe=state['source']!='xato' and fresh and all(-30<=v<=60 for v in state['rooms'])
    state['heaters']=[bool(state['enabled'] and safe and t<sp and t<MAX_TEMP) for t,sp in zip(state['rooms'],state['setpoints'])]

def record():
    x,_=steady(state['outside'])
    with connect() as c:
        c.execute('INSERT INTO samples(ts,t1,t2,t3,te,source,heaters,q1,q2,q3,model1,model2,model3) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)',
          (datetime.now(timezone.utc).isoformat(),*state['rooms'],state['outside'],state['source'],','.join(map(str,state['heaters'])),*Q,*x))

class Telemetry(BaseModel):
    rooms:list[float]=Field(min_length=3,max_length=3)
    outside:float
class Control(BaseModel):
    setpoints:list[float]=Field(min_length=3,max_length=3)
    enabled:bool=True
class Experiment(BaseModel):
    name:str='Tajriba'
    outside:float=5
    q:list[float]=Field(default_factory=lambda:Q.copy(),min_length=3,max_length=3)
    k12:float=K12
    k23:float=K23
    kie:list[float]=Field(default_factory=lambda:KIE.copy(),min_length=3,max_length=3)

@app.get('/api/status')
def status():
    global last_recorded
    if DEMO and (state['updated'] is None or time.time()-state['updated']>2):
        state['rooms']=[20+2*random.random(),19+2*random.random(),18+2*random.random()]; state['outside']=4+random.random()*2; state['updated']=time.time(); state['source']='demo'
    control(); model,res=steady(state['outside'])
    if state['updated'] and time.time()-last_recorded>=5:
        record()
        last_recorded=time.time()
    return {**state,'model':model,'residual_norm':res,'q':Q,'max_temp':MAX_TEMP}

@app.get('/api/history')
def history(limit:int=240):
    limit=max(1,min(limit,2000))
    with connect() as c: rows=c.execute('SELECT * FROM samples ORDER BY id DESC LIMIT ?', (limit,)).fetchall()
    return [dict(r) for r in reversed(rows)]

@app.post('/api/telemetry')
def telemetry(body:Telemetry):
    if any(not -30<=v<=60 for v in body.rooms+[body.outside]): raise HTTPException(422,'Harorat -30..60 °C oraliqda bo‘lishi kerak')
    state.update(rooms=body.rooms,outside=body.outside,source='sensor',updated=time.time()); control(); record()
    return {'ok':True,'heaters':state['heaters']}

@app.post('/api/control')
def set_control(body:Control):
    if any(not 5<=v<=30 for v in body.setpoints): raise HTTPException(422,'Belgilangan harorat 5..30 °C oralig‘ida bo‘lishi kerak')
    state.update(setpoints=body.setpoints,enabled=body.enabled); control(); return {'ok':True,'heaters':state['heaters']}

@app.post('/api/experiments')
def experiment(body:Experiment):
    if any(v<0 for v in body.q) or min(body.k12,body.k23,*body.kie)<=0 or not -50<=body.outside<=50: raise HTTPException(422,'Tajriba parametrlari fizik oraliqda emas')
    try: x,res=steady(body.outside,body.q,body.k12,body.k23,body.kie)
    except ValueError as e: raise HTTPException(422,str(e))
    result={'steady_rooms':x,'residual_norm':res,'heat_balance_w':[body.q[i]+body.kie[i]*(body.outside-x[i])+(body.k12*(x[1]-x[0]) if i==0 else body.k12*(x[0]-x[1]) if i==1 else 0)+(body.k23*(x[2]-x[1]) if i==1 else body.k23*(x[1]-x[2]) if i==2 else 0) for i in range(3)]}
    with connect() as c: c.execute('INSERT INTO experiments(ts,name,params,result) VALUES(?,?,?,?)',(datetime.now(timezone.utc).isoformat(),body.name,body.model_dump_json(),str(result)))
    return {'name':body.name,'parameters':body.model_dump(),'result':result}

@app.get('/api/health')
def health(): return {'ok':True,'database':DB.exists(),'mode':'demo' if DEMO else 'sensor'}
