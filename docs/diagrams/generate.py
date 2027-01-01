"""Write the README diagrams as HTML into the current directory. Run through render.sh."""
CSS=""":root{--bg:#fff;--fg:#1c1c1a;--mute:#5c5b56;--line:#77756e;--box:#f6f5f1;--boxline:#bdb9ae;--new:#2f7a26;--newbg:#e9f4e6;--ask:#1f6fc2;--askbg:#e8f1fb;--warn:#9a5b00;--warnbg:#fbf1dc}
*{box-sizing:border-box}html,body{margin:0;background:var(--bg);color:var(--fg);font:400 14px/1.35 -apple-system,"Segoe UI",Helvetica,Arial,sans-serif}
code{font-family:"SF Mono",Menlo,Consolas,monospace;font-size:13.5px}
.wrap{position:relative;width:1000px}.wrap>*{position:absolute}svg{left:0;top:0}
h1{margin:0;left:20px;top:16px;font-size:23px;font-weight:600}.sub{left:20px;top:48px;color:var(--mute);font-size:15px}
.b{border:1.3px solid var(--boxline);background:var(--box);border-radius:9px;padding:6px 10px;display:flex;flex-direction:column;justify-content:center}
.b b{font-weight:600;font-size:15px}.b.c{text-align:center}.ask{border-color:var(--ask);background:var(--askbg)}.warn{border-color:var(--warn);background:var(--warnbg)}.new{border-color:var(--new);background:var(--newbg)}
.z{border:1.5px dashed #a19d92;border-radius:13px}.z>span{position:absolute;top:-11px;left:14px;background:#fff;padding:0 7px;font-weight:600;color:var(--mute);white-space:nowrap}
.l{background:#fff;padding:0 4px;white-space:nowrap;line-height:18px}.t{line-height:1.4}
.k{white-space:nowrap}.k i{display:inline-block;width:15px;height:13px;border:1.3px solid;border-radius:3px;margin-right:6px;vertical-align:-2px}"""
COL={'':'#77756e','ask':'#1f6fc2','warn':'#9a5b00','new':'#2f7a26'}
class D:
  def __init__(s,name,title,sub): s.n=name;s.h=[f'<h1>{title}</h1><div class="sub">{sub}</div>'];s.s=[]
  def box(s,x,y,w,h,t,body='',c=''): s.h.append(f'<div class="b {c}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">'+(f'<b>{t}</b>' if t else '')+(f'<span>{body}</span>' if body else '')+'</div>')
  def zone(s,x,y,w,h,t,o=14): s.h.insert(1,f'<div class="z" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><span style="left:{o}px">{t}</span></div>')
  def lab(s,x,y,t,c='',mid=True): s.h.append(f'<div class="l" style="left:{x}px;top:{y-9}px;color:{COL[c] if c else "#1c1c1a"};{"transform:translateX(-50%)" if mid else ""}">{t}</div>')
  def text(s,x,y,w,t): s.h.append(f'<div class="t" style="left:{x}px;top:{y}px;width:{w}px">{t}</div>')
  def legend(s,y,items):
    s.h.append(f'<div style="left:20px;top:{y}px;display:flex;gap:22px">'+''.join(f'<span class="k"><i class="b {c}" style="padding:0"></i>{t}</span>' for c,t in items)+'</div>')
  def arr(s,pts,c='',dash=False,both=False):
    k=COL[c]
    def head(a,b):
      import math
      an=math.atan2(b[1]-a[1],b[0]-a[0]);p=[(b[0],b[1])]+[(b[0]-9*math.cos(an+d),b[1]-9*math.sin(an+d)) for d in(.45,-.45)]
      return '<polygon fill="%s" points="%s"/>'%(k,' '.join(f'{x:.1f},{y:.1f}' for x,y in p))
    s.s.append(f'<path d="M'+' L'.join(f'{x} {y}' for x,y in pts)+f'" fill="none" stroke="{k}" stroke-width="1.6" {"stroke-dasharray=\'5 4\'" if dash else ""}/>'+head(pts[-2],pts[-1])+(head(pts[1],pts[0]) if both else ''))
  def line(s,x,y1,y2): s.s.append(f'<path d="M{x} {y1} V{y2}" stroke="#c9c5ba" stroke-width="1.5"/>')
  def save(s,H): open(s.n+'.html','w').write(f'<!doctype html><html lang="en"><meta charset="utf-8"><style>{CSS}</style><body><div class="wrap" style="height:{H}px"><svg width="1000" height="{H}">{"".join(s.s)}</svg>{"".join(s.h)}</div></body></html>')
c=lambda t:f'<code>{t}</code>'

# 1 architecture
d=D('1-architecture','Architecture: where each part runs','Every way in goes through one local daemon. Only the daemon talks to Bluetooth.')
d.legend(78,[('ask','starts the work'),('','part of this project'),('warn','data leaves your machine'),('new','runs without Bluetooth hardware')])
d.zone(20,122,690,960,'Your machine')
d.box(60,145,180,62,'You or a script','ping, discover, send','ask');d.box(265,145,190,62,'MCP client','An editor or agent','ask');d.box(485,145,185,62,'A goal or saved plan','ask, plan run','ask')
d.zone(40,255,650,325,c('ubt')+' process')
d.box(60,290,180,66,c('commands'),'One per CLI verb');d.box(265,290,190,66,c('mcp'),'MCP server on stdio');d.box(485,290,185,66,c('ai'),'Planner and plan replay')
d.box(265,405,405,58,'Shared tool registry','The same 5 tools for the planner, replay and MCP')
d.box(60,510,610,50,c('client'),'Sends one request, reads until its response')
for x in(150,360,577): d.arr([(x,207),(x,290)])
d.lab(150,232,'runs');d.lab(360,232,'JSON-RPC, stdio');d.lab(577,232,'runs')
d.arr([(360,356),(360,405)]);d.arr([(577,356),(577,405)]);d.arr([(150,356),(150,510)]);d.arr([(467,463),(467,510)])
d.arr([(560,560),(560,603)],both=True);d.arr([(560,649),(560,690)],both=True)
d.box(385,603,350-65,46,'','<b>Unix socket</b>, length-prefixed JSON','c')
d.zone(40,690,650,230,c('ubtd')+' daemon: loads one driver per run, set by '+c('--driver'))
d.box(60,722,270,62,c('server'),'Checks and dispatches requests');d.box(400,722,270,62,c('transport.Registry'),'Finds the driver for a transport')
d.arr([(330,753),(400,753)])
d.box(60,836,180,62,c('stub')+' driver','Two simulated peers','new');d.box(265,836,405,62,c('linuxrfcomm')+' driver','Linux only; lists known devices and sends')
d.arr([(480,784),(480,836)]);d.arr([(440,784),(440,810),(150,810),(150,836)])
d.zone(40,958,650,106,'Linux Bluetooth stack (BlueZ and kernel)')
d.box(265,985,190,62,c('bluetoothctl devices'),'Known peers, no scan');d.box(485,985,185,62,'RFCOMM socket','Channels 1 to 30')
d.arr([(360,898),(360,985)]);d.arr([(577,898),(577,985)]);d.lab(360,938,'Discover');d.lab(577,938,'Send')
d.zone(750,255,230,120,'Anthropic cloud');d.box(765,290,200,66,'Claude API',c('ask')+' only; billable','warn')
d.arr([(670,323),(765,323)],'warn',both=True);d.lab(720,308,'HTTPS','warn')
d.zone(750,958,230,106,'Nearby device');d.box(765,985,200,62,'RFCOMM receiver','You provide and pair it','warn')
d.arr([(670,1016),(765,1016)],'warn');d.lab(720,1001,'radio','warn')
d.box(750,570,230,140,'Takeaway','Swap the driver and nothing above it changes. The same commands work on the simulator and on Linux Bluetooth.')
d.text(20,1098,960,'<b>Not built yet:</b> BLE, receiving messages, and macOS or Windows radio drivers.')
d.save(1134)

# 2 components
d=D('2-components','Components: how the Go packages fit together','An arrow means “imports and uses”. Folder names match the repository.')
d.zone(20,96,620,420,c('cli/ubtctl')+' builds '+c('ubt'))
d.box(50,122,350,58,c('main, app'),'Starts the CLI, picks the command, sets the exit code');d.box(450,122,170,58,c('identity'),'Product names')
d.box(50,226,570,58,c('commands'),'ask, capabilities, discover, mcp, ping, plan, send, status, version')
d.box(240,334,170,62,c('ai'),'Planner, plans, tools');d.box(450,334,170,62,c('mcp'),'JSON-RPC server')
d.box(50,440,150,58,c('client'),'Socket calls');d.box(240,440,380,58,c('tools'),'Tool type and registry, with a “mutating” flag')
d.arr([(225,180),(225,226)]);d.arr([(400,151),(450,151)]);d.arr([(535,226),(535,180)])
d.arr([(100,284),(100,440)]);d.arr([(325,284),(325,334)]);d.arr([(535,284),(535,334)]);d.arr([(325,396),(325,440)]);d.arr([(535,396),(535,440)])
d.arr([(240,365),(165,365),(165,440)])
d.zone(665,96,315,420,c('cli/ubtd')+' builds '+c('ubtd'))
d.box(690,122,265,58,c('main'),'Picks one driver, opens the socket');d.box(690,440,200,58,c('server'),'Dispatches requests')
d.arr([(790,180),(790,440)]);d.arr([(925,180),(925,690)])
d.zone(20,552,960,222,c('sdk/go/pkg')+' shared by both binaries',300)
d.box(50,582,350,62,c('protocol'),'Message types, 4-byte length framing, error codes');d.box(450,582,170,62,c('sockaddr'),'Default socket path')
d.box(690,582,200,62,c('transport'),c('Driver')+' interface, registry')
d.arr([(125,498),(125,582)]);d.arr([(790,498),(790,582)])
d.arr([(690,632),(660,632),(660,664),(225,664),(225,644)])
d.box(630,690,150,62,c('stub'),'Simulated');d.box(800,690,155,62,c('linuxrfcomm'),'Linux sockets')
d.arr([(740,690),(740,644)],'new',True);d.arr([(860,690),(860,644)],'new',True);d.lab(800,668,'implements','new')
d.text(50,690,540,'Left out to keep this readable: almost every package also uses '+c('protocol')+'; '+c('commands')+' and '+c('ubtd')+' both use '+c('sockaddr')+'; '+c('ubtd')+' also imports '+c('stub')+'.')
d.box(20,800,960,62,c('sdk/python')+': legacy and separate','Its own PyBluez client and server with a different wire format. It does not connect to '+c('ubtd')+'. Isolated labs only.','warn')
d.save(882)

def seq(d,actors,y0,y1):
  for x,t,b,cl in actors:
    d.line(x,y0+54,y1);d.box(x-80,y0,160,54,t,b,'c '+cl)
def msg(d,a,b,y,t,cl='',dash=False): d.arr([(a,y),(b,y)],cl,dash);d.lab((a+b)/2,y-13,t)
def selfn(d,x,y,w,h,t,cl=''): d.box(x-w/2,y,w,h,'',t,'c '+cl)
def band(d,y,h,t): d.h.insert(1,f'<div style="left:10px;top:{y}px;width:980px;height:{h}px;border:1.3px solid #d9d6cd;border-radius:10px"></div>');d.h.append(f'<div style="left:10px;top:{y}px;background:#ece9e1;border-radius:10px 0 10px 0;padding:4px 12px;font-weight:600">{t}</div>')

# 3 sequence send/discover
A=[(100,'You','terminal','ask'),(300,c('ubt'),'CLI',''),(500,c('ubtd'),'daemon',''),(700,'Driver',c('linuxrfcomm'),''),(900,'Bluetooth','BlueZ or peer','warn')]
d=D('3-sequence-discover-send','Sequence: discover devices, then send a message','The steps with the Linux driver. The stub driver answers by itself and never reaches the last column.')
seq(d,A,88,838);a,b,e,f,g=[x[0] for x in A]
band(d,164,310,'Discover')
msg(d,a,b,222,c('ubt discover'),'ask');msg(d,b,e,256,'request '+c('Discover'));msg(d,e,f,290,c('Discover(…, out)'));msg(d,f,g,324,c('bluetoothctl devices'));msg(d,g,f,358,'known devices',dash=True)
msg(d,f,e,388,'each device',dash=True);msg(d,e,b,418,'one '+c('event')+' per device',dash=True);msg(d,e,b,452,'empty '+c('response')+' = done',dash=True);msg(d,b,a,436,'address, name, RSSI',dash=True)
band(d,490,348,'Send')
msg(d,a,b,548,c('ubt send')+' + address','ask');msg(d,b,e,582,'request '+c('Send'));msg(d,e,f,616,c('Send(ctx, params)'))
selfn(d,700,630,180,42,'check address, channel')
msg(d,f,g,706,'connect, write bytes','warn');msg(d,f,e,740,'bytes, latency',dash=True);msg(d,e,b,774,c('response')+' with result',dash=True);msg(d,b,a,808,c('sent N bytes in X µs'),dash=True)
selfn(d,830,752,250,64,'A successful write does not prove the other app read the message','warn')
d.save(856)

# 4 ask
A=[(100,'You','terminal','ask'),(300,c('ubt ask'),'planner',''),(500,'Claude API','cloud','warn'),(700,'Shared tools','inside '+c('ubt'),''),(900,c('ubtd'),'daemon','')]
d=D('4-sequence-ask','Sequence: ask in plain language','Claude chooses the tools. The tools run on your machine, through the same daemon.')
seq(d,A,88,850);a,b,e,f,g=[x[0] for x in A]
msg(d,a,b,180,c('ubt ask "goal"'),'ask');selfn(d,300,194,180,42,'needs an API key')
band(d,256,436,'Repeats, up to 8 rounds')
msg(d,b,e,314,'goal + tool list','warn');msg(d,e,b,350,'call this tool',dash=True);msg(d,b,f,392,'run the tool with Claude’s arguments')
msg(d,f,g,432,'read tools: always');msg(d,g,f,466,'result',dash=True)
d.box(560,486,410,56,'',c('send_payload')+' with '+c('--dry-run')+': nothing is sent','new')
d.box(560,552,410,56,'',c('send_payload')+' without it: <b>sends, with no confirmation</b>','warn')
msg(d,f,b,640,'result',dash=True);msg(d,b,e,674,'tool result','warn')
msg(d,e,b,736,'final answer',dash=True);msg(d,b,a,770,'answer + token counts',dash=True)
d.box(205,788,190,46,'','with '+c('--save')+': write plan','c')
d.save(866)

# 5 send gates
d=D('5-send-safety','How it works: four ways to send, and what stops each one','Look here before giving an agent access to a real radio.')
d.legend(78,[('ask','who decides to send'),('new','a check in this project'),('warn','no check in this project')])
for x,t in((20,'Way in'),(245,'Who decides'),(470,'What stops a send')): d.text(x,112,300,f'<b>{t}</b>')
R=[('ubt send','You','You type the address and the payload','You typed it','The command itself is the decision',''),
('ubt plan run','You, replaying a file','The steps were recorded earlier','Stops unless you add '+c('--yes'),'Checks every step before it starts','new'),
('ubt ask','Claude','It picks the tool and the arguments','Nothing, unless '+c('--dry-run'),'There is no '+c('--yes')+' on this command','warn'),
('ubt mcp','The MCP client','Its agent calls '+c('send_payload'),'Nothing here','Relies on the client’s own approval','warn')]
for i,(n,w,wb,s,sb,cl) in enumerate(R):
  y=140+i*92;m=y+35
  d.box(20,y,185,70,c(n));d.box(245,y,185,70,w,wb,'ask');d.box(470,y,265,70,s,sb,cl)
  d.arr([(205,m),(245,m)]);d.arr([(430,m),(470,m)]);d.arr([(735,m),(800,m)])
d.box(800,140,180,346,c('ubtd'),'Receives the same '+c('Send')+' request from all four. It cannot tell them apart and asks nothing.<br><br>Then the loaded driver runs:<br><br><b>stub</b><br>simulates the send<br><br><b>linuxrfcomm</b><br>uses the radio')
d.text(20,506,960,'<b>Safest way to experiment:</b> run '+c('ubtd --driver stub')+'. Then even an unwanted send reaches nobody.')
d.save(542)

# 6 protocol
d=D('6-wire-protocol','Wire protocol: what travels over the socket','Every message is one frame. The same id links a request to all of its replies.')
d.text(20,88,600,'<b>One frame</b>')
d.box(20,112,220,62,'4 bytes','Body length, big-endian','c ask');d.box(240,112,740,62,'JSON body, up to 16 MiB',c('id, kind, method, params, result, error'),'c')
d.text(20,200,600,'<b>Most methods:</b> one request, one response')
d.box(20,226,300,62,c('request'),'id 7f… · Ping, Version, Status…','ask');d.arr([(320,257),(390,257)]);d.box(390,226,590,62,c('response'),'id 7f… · '+c('result')+' on success, or '+c('error')+' with a stable code','new')
d.text(20,314,700,'<b>Discover:</b> one request, many events, then a response')
d.box(20,340,210,62,c('request'),'id a2… · Discover','ask');d.box(270,340,190,62,c('event'),'id a2… · device 1');d.box(500,340,190,62,c('event'),'id a2… · device 2');d.box(730,340,250,62,c('response'),'id a2… · empty result = done','new')
for x in(230,460,690): d.arr([(x,371),(x+40,371)])
d.box(20,430,960,62,'Broken frame','Too large, empty or not JSON: '+c('ubtd')+' closes the connection. It sends no error message.','warn')
d.save(512)
