#!/usr/bin/env python3
"""OneRobotAI 1220Voice for MicroDuck software 2026.12.20.
Run sudo python3 MicroDuck_1220Voice.py [--remove]. No cloud credentials required by installer.
"""
import os,sys,subprocess as sp,hashlib,shutil,tempfile,time,json
from pathlib import Path
hashes={'studio/app.py': '30c126c0865705a31bf5727baa1d9745ad6995abcaeeb7cf2d4dcd76cbb0e378', 'studio/tts.py': '2cf13b98e3eb9e2e5c5c76adcec8a636d8322262e31594cc4edc13c96779ba63', 'studio/ai_service.py': 'ad70adf122b5e8d6cdebfa935cedd70fb451398eac67b521a108c03db7e089dd', 'web/settings-ai.js': '1095cedd77c8754a8ef853a2a5d4d27fdcf2d27866b980d7bb52dcc4fe28a44c'}
module=r"""import asyncio, time, json, wave, io, array, select, subprocess as sp
import urllib.request, base64, uuid, threading, os, tempfile
from collections import deque
from pathlib import Path

def check(test,msg):
    if not test:raise RuntimeError(msg)
def frames(c,stop):
    with sp.Popen(['arecord','-q','-D',c['device'],'-t','raw','-f','S16_LE','-c','2','-r','48000','-'],stdout=sp.PIPE,bufsize=0) as p:
        try:
            while not stop.is_set():
                b=bytearray()
                while len(b)<3840:
                    if stop.is_set():return
                    check(select.select([p.stdout],[],[],3)[0],'麦克风超时')
                    part=p.stdout.read(3840-len(b))
                    check(part,'麦克风不可用，请检查 arecord -l、原有监听和声卡权限')
                    b.extend(part)
                x=array.array('h',b)[c['channel']::2]
                y=array.array('h',((a+b+d)//3 for a,b,d in zip(x[::3],x[1::3],x[2::3])))
                level=max(0,sum(a*a for a in y)/320-(sum(y)/320)**2)**0.5
                yield level,y.tobytes()
        finally:
            if p.poll() is None:p.terminate()
            try:p.wait(1)
            except sp.TimeoutExpired:p.kill()
def capture(c,source):
    pre=deque(maxlen=18)
    data=[]
    high=low=hits=0
    for level,b in source:
        loud=level>=c['threshold']
        if not data:
            pre.append(b)
            high=high+1 if loud else 0
            if high>=4:data=list(pre);hits=4
            continue
        data.append(b)
        hits+=int(loud)
        low=0 if loud else low+1
        if low>=38 or len(data)>=750:
            if hits>=12 and low>=38:
                f=io.BytesIO()
                with wave.open(f,'wb') as w:
                    w.setparams((1,2,16000,0,'NONE',''))
                    w.writeframes(b''.join(data))
                return f.getvalue()
            data=[];pre.clear();high=low=hits=0
class Direct(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args):return None

def recognize(key,a):
    headers={'X-Api-Key':key,'X-Api-Request-Id':str(uuid.uuid4()),'X-Api-Sequence':'-1',
             'X-Api-Resource-Id':'volc.bigasr.auc_turbo','Content-Type':'application/json'}
    payload=dict(user=dict(uid='duck'),audio=dict(data=base64.b64encode(a).decode()),request=dict(model_name='bigmodel'))
    req=urllib.request.Request('https://openspeech.bytedance.com/api/v3/auc/bigmodel/recognize/flash',json.dumps(payload).encode(),headers)
    with urllib.request.build_opener(Direct).open(req,timeout=18) as r:
        return (json.loads(r.read(1048576))['result'] or {}).get('text','').strip()[:500]

class Talk:
    def __init__(self,ai,folder):
        self.ai=ai
        # Session only; Studio owns all credentials.
        self.task=None
        self.state='未开启'
        self.lock=asyncio.Lock()
        self.limit=240
        self.level=0
        self.stop=threading.Event()
        self.playing=None
    def active(self):
        return bool(self.task and not self.task.done())
    def record(self,stop):
        c=dict(channel=1,device='plughw:CARD=aic3104,DEV=0',threshold=self.limit)
        src=frames(c,stop)
        def meter():
            for level,data in src:
                self.level=int(level)
                yield level,data
        try:return capture(c,meter())
        finally:src.close()
    async def end(self):
        self.stop.set()
        if self.active():
            self.task.cancel()
            await asyncio.gather(self.task,return_exceptions=True)
        self.state='已关闭'
    async def handle(self,body):
        async with self.lock:
            op=body['op']
            if op=='talk_stop':await self.end()
            elif op=='talk_start' and not self.active():
                limit=body.get('limit')
                if type(limit)!=int or not 20<=limit<=20000 or body.get('consent') is not True:
                    return dict(ok=False,error='请确认上传授权及门限')
                cfg=self.ai.tts._read()
                view=self.ai.store.view()
                ident=view['current_id']
                if not ident or not cfg['api_key'] or cfg['provider']!='volcano':
                    return dict(ok=False,error='请选定当前 AI 连接并保存豆包语音合成 2.0 Key')
                self.limit=limit
                self.stop=threading.Event()
                self.state='启动中'
                self.task=asyncio.create_task(self.loop(ident,cfg['api_key'],self.stop))
            return dict(talk=dict(active=self.active(),state=self.state,limit=self.limit,level=self.level))
    async def loop(self,ident,key,stop):
        h=[];last=0
        try:
            while not stop.is_set():
                self.state='正在听 · 说完请停顿一秒'
                a=await asyncio.to_thread(self.record,stop)
                if not a or stop.is_set():return
                self.state='识别中'
                t=await asyncio.to_thread(recognize,key,a)
                if not t:continue
                if t.strip('，。！？!?. ') in ('停止聊天','退出对话','小鸭停止聊天'):
                    self.state='语音已关闭';return
                self.state='生成回答'
                view=self.ai.store.view()
                if view['current_id']!=ident or self.ai.tts._read()['api_key']!=key:
                    self.state='配置变更，请重新开启';return
                item=next(i for i in view['connections'] if i['id']==ident)
                if time.monotonic()-last>120:h=[]
                user=dict(role='user',content=t)
                result=await self.ai.handle(dict(op='chat',id=ident,revision=item['revision'],messages=h+[user]),handsfree=True)
                self.state='回答中'
                await self.ai.tts.start(result['text'],automatic=False)
                self.playing=self.ai.tts.task
                await asyncio.shield(self.playing)
                self.playing=None
                if self.ai.tts.status.get('error'):
                    self.state='播放失败，请检查音色和声卡';return
                h=(h+[user,dict(role='assistant',content=result['text'][:500])])[-6:]
                last=time.monotonic()
                await asyncio.sleep(.6)
        except asyncio.CancelledError:
            if self.playing and self.playing is self.ai.tts.task:self.ai.tts.stop_playback()
            raise
        except Exception:
            self.state={'识别中':'识别失败，请检查网络与极速识别权限','生成回答':'请先测试当前文字模型','回答中':'请检查鸭子试听或声卡占用'}.get(self.state,'录音失败，请关闭其他监听，检查板载麦克风')
        finally:
            self.level=0
            stop.set()
"""
panel=r"""function DuckTalk({api}){
 const [s,set]=useState({}),[yes,consent]=useState(false),[limit,change]=useState('240'),[err,error]=useState('');
 const busy=useRef(false);
 async function send(op){
  if(busy.current)return;
  busy.current=true;
  try{
   const r=await api('/api/ai',{op,limit:Number(limit),consent:yes},8000);
   if(r.ok){set(r.talk);error('')}else error(r.error||'请求失败')
  }catch{error('请检查 Studio 连接')}finally{busy.current=false}
 }
 useEffect(()=>{send('talk_get');let id=setInterval(()=>send('talk_get'),2000);return ()=>clearInterval(id)},[]);
 return html`<section class="board" style="padding:16px;margin:14px 0">
 <h3>板载麦克风对话 · OneRobotAI 1220Voice</h3>
 <p>使用当前文字模型及豆包语音合成 2.0 的 Key，需开通极速识别。先关闭原有监听。重启后保持关闭。</p>
 <p role="status">${s.state}　音量 ${s.level||0}　${s.active?'门限 '+s.limit:''}</p>
 ${s.active?html`<button type="button" onClick=${()=>send('talk_stop')}>停止监听</button><p>关闭网页后继续监听。也可说“停止聊天”。</p>`:html`
 <label>音量门限（20–20000）<input type="number" value=${limit} onInput=${e=>change(e.target.value)}/></label>
 <p>无唤醒词。附近语音会上传豆包，文字和最近三轮上下文发送到当前模型，回复交豆包合成，可能计费。</p>
 <label style="flex-direction:row"><input type="checkbox" style="width:auto" checked=${yes} onChange=${e=>consent(e.target.checked)}/>同意本次开启并上传</label>
 <button type="button" disabled=${!yes} onClick=${()=>send('talk_start')}>开启板载对话</button>`}
 ${err?html`<p role="alert">${err}</p>`:null}</section>`
}
"""
unit='microduck-studio.service'
def once(s,a,b):
    if s.count(a)!=1:raise ValueError('基线不匹配 '+a[:35])
    return s.replace(a,b)
def patch(root):
    for p,digest in hashes.items():
        if hashlib.sha256((root/p).read_bytes()).hexdigest()!=digest:raise ValueError('版本不匹配 '+p)
    a=(root/'studio/app.py').read_text()
    a=once(a,'    microphone_settings = MicrophoneSettings','    from .onerobot_talk import Talk\n    talk = Talk(ai,state_dir)\n    microphone_settings = MicrophoneSettings')
    a=once(a,'result = await ai.handle(body)',"""if isinstance(body,dict) and body.get('op') in ('talk_start','talk_get','talk_stop'):
                    result = await talk.handle(body)
                else:
                    result = await ai.handle(body)""")
    a=once(a,'        await ai.stop()','        await talk.end()\n        await ai.stop()')
    b=(root/'studio/ai_service.py').read_text()
    b=once(b,'def handle(self, body):','def handle(self, body, *, handsfree=False):')
    b=once(b,"if op=='chat' else ([],{})","if op=='chat' and not handsfree else ([],{})")
    b=once(b,"if any(c.get('function'","if handsfree: calls=[]\n        if any(c.get('function'")
    b=once(b,"if op == 'chat':\n            try:","if op == 'chat' and not handsfree:\n            try:")
    js=(root/'web/settings-ai.js').read_text()
    js=once(js,'<${TtsSettings} api=${api} />','<${TtsSettings} api=${api} />\n    <${DuckTalk} api=${api} />')+'\n'+panel
    out={'studio/onerobot_talk.py':module,'studio/ai_service.py':b,'studio/app.py':a,'web/settings-ai.js':js}
    for p,s in out.items():
        if p.endswith('.py'):compile(s,p,'exec')
    return out
def system(*args):
    return sp.check_output(['systemctl',*args],text=True).strip()
def locate():
    pid=int(system('show',unit,'-p','MainPID','--value'))
    proc=Path('/proc')/str(pid)
    roots=[(proc/'cwd').resolve()]
    for arg in (proc/'cmdline').read_bytes().decode().split(chr(0)):
        if arg.endswith('/run.py'):roots.insert(0,Path(arg).resolve().parent)
    for root in roots:
        if all((root/p).is_file() for p in hashes):return root
    sys.exit('无法定位正在运行的 1220 Studio，未改动')
def main():
    if os.geteuid()!=0:sys.exit('请使用 sudo python3')
    if sys.argv[1:] not in ([],['--remove']):sys.exit('仅支持 --remove 或无参数')
    saved=Path('/opt/onerobot-1220voice')
    remove=bool(sys.argv[1:])
    # Never edit the managed software tree. A systemd mount namespace overlays
    # files for this service only. Keep the original versioned path as target.
    drop=Path('/etc/systemd/system/microduck-studio.service.d/90-onerobot-talk.conf')
    if remove:
        if not drop.exists() or not drop.read_text().startswith(('# OneRobotAI 1220Voice\n','# OneRobotAI 1220Plus\n')):sys.exit('没有本版配置')
        drop.unlink()
        system('daemon-reload')
        system('restart',unit)
        print('已恢复原版 Studio');return
    if drop.exists():sys.exit("已有 Studio 对话扩展，请先卸载旧版本或检查是否已安装。")
    if not all(shutil.which(i) for i in ("arecord","aplay")):sys.exit("缺少 ALSA 录音或播放工具")
    root=locate()
    if any((root/p).is_symlink() for p in hashes):sys.exit('不支持符号链接文件')
    out=patch(root)
    if drop.exists() or not str(root).startswith(('/opt/','/home/','/usr/')) or any(x in str(root) for x in ' :%\n'):sys.exit('已安装或路径不支持')
    saved.mkdir(parents=True,exist_ok=True)
    stage=Path(tempfile.mkdtemp(dir=saved))
    stage.chmod(0o755)
    # Insert the module in app.py without creating a mount point in the original tree.
    saved.chmod(0o755)
    code=out.pop('studio/onerobot_talk.py')
    out['studio/app.py']=out['studio/app.py'].replace('    from .onerobot_talk import Talk','    Talk = _OneRobotTalk')
    out['studio/app.py']+='\n_talk_scope = {}\nexec('+repr(code)+', _talk_scope)\n_OneRobotTalk = _talk_scope["Talk"]\n'
    compile(out['studio/app.py'],'app.py','exec')
    lines=['# OneRobotAI 1220Voice','[Service]','Environment=PYTHONPYCACHEPREFIX=/run/onerobot-talk-cache']
    for p,s in out.items():
        src=stage/Path(p).name
        src.write_text(s)
        src.chmod(0o644)
        lines.append('BindReadOnlyPaths='+str(src)+':'+str(root/p))
    drop.parent.mkdir(parents=True,exist_ok=True)
    try:
        with drop.open('x') as f:f.write('\n'.join(lines)+'\n')
        system('daemon-reload')
        system('restart',unit)
        time.sleep(4)
        if system('is-active',unit)!='active':raise RuntimeError('启动失败')
        pid=system('show',unit,'-p','MainPID','--value')
        for p,s in out.items():
            if (Path('/proc')/pid/'root'/str(root).lstrip('/')/p).read_text()!=s:raise RuntimeError('挂载未生效')
        print('1220Voice 已安装，刷新更多 → AI 对话。升级系统前请先 --remove。')
    except BaseException:
        if drop.exists() and str(stage) in drop.read_text():drop.unlink()
        system('daemon-reload')
        system('restart',unit)
        raise
if __name__=='__main__':main()
