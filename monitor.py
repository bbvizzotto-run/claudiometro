"""Claude-O-Meter: official Claude Code statusLine to USB serial."""
import argparse, json, math, os, sys, tempfile, time
from pathlib import Path
CACHE = Path.home()/'.claude-o-meter'/'usage.json'

def number(x):
    return type(x) in (int,float) and math.isfinite(x)

def capture(data, now):
    rate = data.get('rate_limits') or {}
    out = {}
    for name in ('five_hour','seven_day'):
        w = rate.get(name) or {}
        p,r = w.get('used_percentage'),w.get('resets_at')
        if number(p) and number(r) and r>now:
            out[name] = {'used_percentage':max(0,min(100,p)), 'resets_at':r}
    return {'captured_at':now,'rate_limits':out}

def packet(cache, now, interval=60, max_age=900):
    result={'v':1,'status':'error','interval':interval}
    age=now-cache.get('captured_at',0)
    if age<0 or age>max_age: return result
    for key,name,mins in [('primary','five_hour',300),('secondary','seven_day',10080)]:
        w=cache.get('rate_limits',{}).get(name,{})
        p,r=w.get('used_percentage'),w.get('resets_at')
        result[key]={'remaining':round(100-max(0,min(100,p)),1),'minutes':mins,'reset':max(0,int(r-now))} if number(p) and number(r) and r>now else None
    if result['primary'] or result['secondary']: result['status']='ok'
    return result

def save(data):
    CACHE.parent.mkdir(parents=True,exist_ok=True)
    fd,path=tempfile.mkstemp(dir=CACHE.parent)
    try:
        with os.fdopen(fd,'w',encoding='utf-8') as f: json.dump(data,f)
        os.replace(path,CACHE)
    finally:
        if os.path.exists(path): os.unlink(path)

def statusline():
    try:
        data=capture(json.load(sys.stdin),time.time())
        if data['rate_limits']: save(data)
        parts=[f"{name}: {100-w['used_percentage']:.0f}% livre" for name,w in data['rate_limits'].items()]
        print('Claude-O-Meter | '+(' | '.join(parts) or 'Sem dados'))
    except Exception: print('Claude-O-Meter | Sem dados')

def install():
    import shutil
    config=Path(os.environ.get('CLAUDE_CONFIG_DIR',str(Path.home()/'.claude')))/'settings.json'
    config.parent.mkdir(parents=True,exist_ok=True)
    data=json.loads(config.read_text(encoding='utf-8-sig')) if config.exists() else {}
    command=f'"{Path(sys.executable).as_posix()}" "{Path(__file__).resolve().as_posix()}" --statusline'
    desired={'type':'command','command':command}
    if data.get('statusLine')==desired: print('Ja configurado.'); return
    if data.get('statusLine'):
        print('StatusLine existente. Nenhuma alteracao. Integre manualmente:',command); return
    if config.exists(): shutil.copy2(config,config.with_name('settings.json.claude-meter-backup-'+str(time.time_ns())))
    data['statusLine']=desired
    config.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print('Configurado:',config)

def demo(interval):
    return {'v':1,'status':'demo','primary':{'remaining':78,'minutes':300,'reset':9780},'secondary':{'remaining':34,'minutes':10080,'reset':310860},'interval':interval}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for opt in ('statusline','install','list','once','demo'): ap.add_argument('--'+opt,action='store_true')
    ap.add_argument('--port'); ap.add_argument('--interval',type=int,default=60); ap.add_argument('--max-age',type=int,default=900)
    a=ap.parse_args()
    if a.statusline: return statusline()
    if a.install: return install()
    if a.list:
        from serial.tools import list_ports
        for p in list_ports.comports(): print(p.device,p.description)
        return
    if not 15<=a.interval<=3600 or a.max_age< a.interval: ap.error('intervalo 15-3600; max-age >= intervalo')
    if not a.once and not a.port: ap.error('use --port COMx ou --once')
    if not a.once: import serial
    link=None
    try:
        while True:
            try: data=demo(a.interval) if a.demo else packet(json.loads(CACHE.read_text()),time.time(),a.interval,a.max_age)
            except (OSError,ValueError,TypeError,AttributeError): data={'v':1,'status':'error','interval':a.interval}
            if a.once: print(json.dumps(data,indent=2)); return int(data['status']=='error')
            try:
                if link is None:
                    link=serial.Serial(a.port,115200,timeout=1,write_timeout=2); link.dtr=False; link.rts=False; time.sleep(2)
                link.write((json.dumps(data,separators=(',',':'))+'\n').encode('ascii'))
                print(time.strftime('%H:%M:%S'),a.port,data['status'],flush=True)
            except (serial.SerialException,OSError) as e:
                print('USB:',e,flush=True)
                if link: link.close()
                link=None
            time.sleep(a.interval)
    except KeyboardInterrupt: pass
    finally:
        if link: link.close()
if __name__=='__main__': raise SystemExit(main())
