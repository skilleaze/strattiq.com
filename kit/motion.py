"""STRATTIQ motion-graphics explainer (1080x1920, 30fps), voiced.
Usage: python3 motion.py <plan.json> <voice.wav> <out_dir>
plan.json: {"starts":[scene start seconds x9], "words":[{"w","s","e"}], "scenes":[{"type":..., ...fields}]}
Scene types: see the B registry (hook, code, equal, tokens, cost, phone, clock, network, comment, cursorhook, inbox, desktop, timer, checklist, alert, shields, wavehook, mixer, donut, spike, router, verdict, terminal). Times are voice times; a 0.25 s lead-in is added."""
import json, sys, os, asyncio, subprocess, math, wave, struct
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.abspath(__file__)); F = ROOT + "/fonts"
plan = json.load(open(sys.argv[1])); VOICE = os.path.abspath(sys.argv[2]); OUT = os.path.abspath(sys.argv[3])
os.makedirs(OUT + "/frames", exist_ok=True)
FPS, LEAD = 30, 0.25
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", VOICE], capture_output=True, text=True).stdout) + LEAD + 0.5
for w in plan["words"]: w["s"] += LEAD; w["e"] += LEAD
plan["starts"] = [0] + [s + LEAD for s in plan["starts"][1:]]
LOGO = f"file://{ROOT}/img/strattiq-logo-reversed.png"; MARK = f"file://{ROOT}/img/strattiq-mark-reversed.png"

def font(fam, w, path): return f"@font-face{{font-family:'{fam}';font-weight:{w};src:url('file://{path}') format('woff2');}}"
FONTS = "".join([font("Archivo", w, f"{F}/fontsource-archivo-5.3.1/files/archivo-latin-{w}-normal.woff2") for w in (400, 600, 700, 800)]
                + [font("Orbitron", w, f"{F}/fontsource-orbitron-5.3.1/files/orbitron-latin-{w}-normal.woff2") for w in (500, 600, 700)])

PAGE = r"""<!doctype html><html><head><meta charset='utf-8'><style>__FONTS__
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;background:#0F1416;overflow:hidden;font-family:Archivo;color:#F2F5F5}
.q{position:absolute}
.sc{position:absolute;inset:0;visibility:hidden}
.orb{font-family:Orbitron;font-weight:700}
.tag{font-family:Orbitron;font-weight:700;font-size:28px;color:#0F1416;background:#2EC4B6;padding:10px 18px;letter-spacing:.12em}
.h1{font-weight:800;font-size:84px;line-height:1.02;letter-spacing:-.02em}
.lbl{font-family:Orbitron;font-weight:600;font-size:24px;letter-spacing:.2em;color:#2EC4B6}
.card{background:#162024;border:2px solid rgba(46,196,182,.35)}
#bg{position:absolute;inset:-90px;background-image:linear-gradient(rgba(242,245,245,.05) 1px,transparent 1px),linear-gradient(90deg,rgba(242,245,245,.05) 1px,transparent 1px);background-size:90px 90px}
#glow{position:absolute;width:1400px;height:1400px;left:-160px;top:100px;background:radial-gradient(circle,rgba(46,196,182,.16),rgba(15,20,22,0) 60%)}
#cap{position:absolute;left:60px;right:60px;top:1430px;text-align:center;font-weight:800;font-size:62px;line-height:1.18;z-index:8}
#cap span{opacity:0}#cap span.on{opacity:1}#cap span.now{color:#2EC4B6}
#top{position:absolute;left:70px;right:70px;top:84px;display:flex;justify-content:space-between;align-items:center;z-index:9}
#bar{position:absolute;left:0;top:0;height:6px;background:#2EC4B6;z-index:9}
#wipe{position:absolute;top:-200px;height:2400px;width:1300px;background:#2EC4B6;z-index:7;transform:skewX(-12deg)}
#wipe2{position:absolute;top:-200px;height:2400px;width:1300px;background:#0F1416;z-index:7;transform:skewX(-12deg)}
</style></head><body>
<div id="bg"></div><div id="glow"></div>
<div id="scenes"></div>
<div id="wipe"></div><div id="wipe2"></div>
<div id="top"><img src="__LOGO__" style="height:52px"><div class="lbl">AI BRIEF</div></div>
<div id="cap"></div><div id="bar"></div>
<script>
const P=__PLAN__, DUR=__DUR__, MARK="__MARK__";
const ST=P.starts, W=P.words, SC=P.scenes;
const END=ST.map((s,i)=>i<ST.length-1?ST[i+1]:DUR);
const cl=x=>Math.max(0,Math.min(1,x)), eo=x=>1-Math.pow(1-cl(x),3), eio=x=>{x=cl(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2};
const back=x=>{x=cl(x);const c=1.4;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
const pr=(a,t0,d)=>eo((a-t0)/d);
const esc=t=>(t||'').replace(/&/g,'&amp;').replace(/</g,'&lt;');
const wt=(re,after,def)=>{const r=new RegExp(re,'i');const w=W.find(w=>w.s>=after-0.05&&r.test(w.w));return w?w.s:def};
const CHECK=`<svg width="40" height="40" viewBox="0 0 40 40"><path d="M8 21 L17 29 L33 11" fill="none" stroke="#2EC4B6" stroke-width="5"/></svg>`;
const DOC=(w,h)=>`<div style="width:${w}px;height:${h}px;background:#F2F5F5;padding:${h*.12}px ${w*.14}px">${[1,.8,.95,.6,.85,.7].map(k=>`<div style="height:${h*.05}px;width:${k*100}%;background:#9FB1B5;margin-bottom:${h*.075}px"></div>`).join('')}</div>`;
const root=document.getElementById('scenes');
const B={}; // builders: html + anim(a,$,s,t0)
B.hook={html:s=>`
 <div class="q orb" id="n3" style="left:60px;top:250px;font-size:520px;line-height:1;color:#2EC4B6">3</div>
 <div class="q" style="left:470px;top:350px;width:580px">${s.lines.map((l,i)=>`<div class="h1 kw" style="font-size:78px;margin-bottom:6px">${l}</div>`).join('')}
   <div class="q" id="ul" style="left:0;top:${s.lines.length*96+14}px;height:12px;width:0;background:#2EC4B6"></div></div>
 <svg class="q" style="left:0;top:900px" width="1080" height="420"><path id="sky" fill="none" stroke="#2EC4B6" stroke-width="4"/></svg>
 <div class="q lbl" id="dxb" style="left:70px;top:1340px">DUBAI · BUSINESS · AI</div>`,
 init:($)=>{let x=0,d='M0 400';const b=[[60,120],[50,180],[40,90],[70,230],[30,150],[90,200],[24,390],[90,210],[40,140],[60,260],[50,170],[80,120],[40,200],[60,150],[60,100]];
  b.forEach(([w,h],i)=>{if(i===6){d+=` L${x} 340 L${x+6} 230 L${x+9} 120 L${x+12} 10 L${x+15} 120 L${x+18} 230 L${x+24} 340`;x+=w;}else{d+=` L${x} ${400-h} L${x+w} ${400-h}`;x+=w;}d+=` L${x} 400`;});
  d+=` L1080 400`;const p=$('#sky');p.setAttribute('d',d);const L=p.getTotalLength();p.style.strokeDasharray=L;p.dataset.L=L;},
 anim:(a,$,s,t0)=>{const n=$('#n3');n.style.transform=`scale(${.4+.6*back(a/.5)})`;n.style.opacity=cl(a/.2);
  [...$.all('.kw')].forEach((e,i)=>{const k=pr(a,.25+i*.28,.4);e.style.opacity=k;e.style.transform=`translateX(${(1-k)*80}px)`;});
  const tw=wt('week',t0,t0+1.6)-t0;$('#ul').style.width=(eo((a-tw)/.4)*420)+'px';
  const p=$('#sky');p.style.strokeDashoffset=p.dataset.L*(1-eio((a-.6)/2.6));$('#dxb').style.opacity=pr(a,1.8,.5);}};
B.code={html:s=>`
 <div class="q" style="left:70px;top:230px"><span class="tag">${s.tag}</span></div>
 <div class="q h1 ti" style="left:70px;top:310px;font-size:72px;width:940px">${s.title}</div>
 <div class="q card win" style="left:70px;top:520px;width:940px;height:440px">
  <div style="height:50px;border-bottom:2px solid rgba(46,196,182,.25);display:flex;gap:12px;align-items:center;padding-left:22px">${'<i style="width:14px;height:14px;background:#2EC4B6;opacity:.7"></i>'.repeat(3)}<span class="lbl" style="margin-left:20px;font-size:18px">MODEL 5.6</span></div>
  <div style="padding:26px 30px">${[[0,.62],[1,.48],[1,.74],[2,.40],[1,.56],[0,.30],[1,.68]].map(([ind,w],i)=>`<div class="cl" data-w="${w}" style="height:22px;margin:0 0 20px ${ind*50}px;width:0;background:${i%3==0?'#2EC4B6':'rgba(242,245,245,.55)'}"></div>`).join('')}</div>
 </div>
 <div class="q" style="left:70px;top:1010px;width:940px">${s.bars.map((b,i)=>`<div class="br" style="margin-bottom:34px"><div style="display:flex;justify-content:space-between;font-size:38px;font-weight:700;margin-bottom:12px"><span>${b[0]}</span><span class="pc orb" style="color:#2EC4B6;font-size:34px">+0%</span></div><div style="height:22px;background:rgba(242,245,245,.08)"><div class="bf" data-v="${b[1]}" style="height:100%;width:0;background:#2EC4B6"></div></div></div>`).join('')}</div>`,
 anim:(a,$,s,t0)=>{$('.ti').style.opacity=pr(a,0,.4);$('.ti').style.transform=`translateY(${(1-pr(a,0,.5))*40}px)`;
  const w=$('.win');w.style.opacity=pr(a,.2,.4);w.style.transform=`translateY(${(1-pr(a,.2,.6))*60}px)`;
  [...$.all('.cl')].forEach((e,i)=>{e.style.width=(eo((a-.5-i*.28)/.35)*e.dataset.w*100)+'%';});
  const keys=['coding','analysis','visual'];
  [...$.all('.br')].forEach((e,i)=>{const t=wt(keys[i],t0,t0+2+i)-t0;const k=eio((a-t)/.8);e.style.opacity=cl((a-t+.3)/.3);
   e.querySelector('.bf').style.width=(k*e.querySelector('.bf').dataset.v)+'%';e.querySelector('.pc').textContent='+'+Math.round(k*s.bars[i][2])+'%';});}};
B.equal={html:s=>`
 <div class="q h1 ti" style="left:70px;top:260px;font-size:80px;width:940px">${s.title}</div>
 <div class="q card ca" style="left:70px;top:470px;width:380px;height:300px;display:flex;flex-direction:column;align-items:center;justify-content:center"><div class="lbl">BEFORE</div><div class="orb" style="font-size:120px;margin-top:10px">5.5</div></div>
 <div class="q orb eq" style="left:470px;top:520px;width:140px;text-align:center;font-size:170px;color:#2EC4B6;line-height:1">=</div>
 <div class="q card cb" style="left:630px;top:470px;width:380px;height:300px;display:flex;flex-direction:column;align-items:center;justify-content:center;border-color:#2EC4B6"><div class="lbl">NOW</div><div class="orb" style="font-size:120px;margin-top:10px;color:#2EC4B6">5.6</div></div>
 <div class="q lbl pl" style="left:70px;top:810px;font-size:30px">SAME PRICE PER TOKEN</div>
 <svg class="q" style="left:70px;top:880px" width="940" height="460"><g stroke="rgba(242,245,245,.12)">${[0,1,2,3].map(i=>`<line x1="0" x2="940" y1="${40+i*120}" y2="${40+i*120}"/>`).join('')}</g>
  <path id="ln" d="M0 400 C 200 390, 320 330, 470 260 S 760 80, 930 50" fill="none" stroke="#2EC4B6" stroke-width="8"/><circle id="dot" r="16" fill="#2EC4B6"/>
  <text x="0" y="450" fill="#F2F5F5" font-family="Archivo" font-weight="700" font-size="34">${s.chart}</text></svg>`,
 init:$=>{const p=$('#ln');const L=p.getTotalLength();p.style.strokeDasharray=L;p.dataset.L=L;},
 anim:(a,$,s,t0)=>{$('.ti').style.opacity=pr(a,0,.4);
  $('.ca').style.transform=`translateX(${(1-pr(a,.1,.5))*-500}px)`;$('.cb').style.transform=`translateX(${(1-pr(a,.1,.5))*500}px)`;
  $('.eq').style.transform=`scale(${back((a-.5)/.4)})`;$('.pl').style.opacity=pr(a,.7,.4);
  const p=$('#ln'),k=eio((a-.9)/1.6);p.style.strokeDashoffset=p.dataset.L*(1-k);const pt=p.getPointAtLength(p.dataset.L*k);$('#dot').setAttribute('cx',pt.x);$('#dot').setAttribute('cy',pt.y);$('#dot').style.opacity=k>0?1:0;}};
B.tokens={html:s=>`
 <div class="q" style="left:70px;top:230px"><span class="tag">${s.tag}</span></div>
 <div class="q h1 ti" style="left:70px;top:310px;font-size:72px">${s.title}</div>
 ${[...Array(9)].map((_,i)=>`<div class="q dc" style="left:${80+(i%5)*190}px;top:${470+(i>4?120:0)}px">${DOC(110,140)}</div>`).join('')}
 <svg class="q" style="left:240px;top:640px" width="600" height="600"><circle cx="300" cy="300" r="250" fill="none" stroke="rgba(242,245,245,.1)" stroke-width="26"/>
  <circle id="ring" cx="300" cy="300" r="250" fill="none" stroke="#2EC4B6" stroke-width="26" transform="rotate(-90 300 300)" stroke-dasharray="1571" stroke-dashoffset="1571"/></svg>
 <div class="q orb ct" style="left:240px;top:870px;width:600px;text-align:center;font-size:74px;color:#F2F5F5">0</div>
 <div class="q lbl" style="left:240px;top:1000px;width:600px;text-align:center;font-size:26px">TOKENS IN ONE GO</div>`,
 anim:(a,$,s,t0)=>{$('.ti').style.opacity=pr(a,0,.4);
  [...$.all('.dc')].forEach((e,i)=>{const t=.3+i*.12;const k=eio((a-t-.6)/.8);const ap=pr(a,t,.3);
   const cx=540-55,cy=940-70;const x0=80+(i%5)*190,y0=470+(i>4?120:0);
   e.style.left=(x0+(cx-x0)*k)+'px';e.style.top=(y0+(cy-y0)*k)+'px';e.style.opacity=ap*(1-cl((k-.45)/.3));e.style.transform=`scale(${1-.7*k}) rotate(${(i%2?8:-8)*(1-ap)}deg)`;});
  const k=eio((a-1.0)/(s.count_dur||3.2));$('#ring').style.strokeDashoffset=1571*(1-k);$('.ct').textContent=Math.round(k*1000000).toLocaleString('en-US');}};
B.cost={html:s=>`
 <div class="q h1 ti" style="left:70px;top:250px;font-size:76px;width:940px">${s.title}</div>
 <div class="q dk" style="left:70px;top:460px">${DOC(420,560)}<div class="q sl" style="left:0;top:0;width:420px;height:8px;background:#2EC4B6"></div></div>
 <div class="q" style="left:540px;top:520px;width:480px"><div class="lbl">COST</div><div class="orb pr" style="font-size:112px;color:#2EC4B6;line-height:1.1">$0.00</div><div style="font-size:34px;font-weight:600;color:#C8D2D4">per million tokens in</div></div>
 <div class="q" style="left:540px;top:820px;width:480px">${s.chips.map(c=>`<div class="ch card" style="display:flex;align-items:center;gap:16px;padding:18px 22px;margin-bottom:20px;font-size:38px;font-weight:700">${CHECK}${c}</div>`).join('')}</div>`,
 anim:(a,$,s,t0)=>{$('.ti').style.opacity=pr(a,0,.4);const d=$('.dk');d.style.opacity=pr(a,.1,.4);d.style.transform=`translateY(${(1-pr(a,.1,.6))*80}px)`;
  $('.sl').style.top=(560*((a*0.6)%1))+'px';$('.sl').style.opacity=a>.5?1:0;
  const k=eio((a-.4)/1.4);$('.pr').textContent='$'+(k*s.price).toFixed(2);
  [...$.all('.ch')].forEach((e,i)=>{const t=1.2+i*.45;e.style.opacity=pr(a,t,.3);e.style.transform=`translateX(${(1-pr(a,t,.4))*60}px)`;});}};
B.phone={html:s=>`
 <div class="q" style="left:70px;top:230px"><span class="tag">${s.tag}</span></div>
 <div class="q h1 ti" style="left:70px;top:300px;font-size:64px;width:940px">${s.title}</div>
 <div class="q ph" style="left:250px;top:470px;width:580px;height:900px;background:#162024;border:10px solid #2A3639;border-radius:46px;overflow:hidden">
  <div style="height:110px;background:#1E2B2F;display:flex;align-items:center;gap:18px;padding:30px 28px 0"><div style="width:58px;height:58px;border-radius:50%;background:#2EC4B6;display:flex;align-items:center;justify-content:center"><img src="${MARK}" style="width:34px"></div><div><div style="font-size:30px;font-weight:700">AI agent</div><div class="tp" style="font-size:22px;color:#2EC4B6">online</div></div></div>
  <div style="padding:26px 24px">${s.chat.map((m,i)=>`<div class="mb" style="display:flex;justify-content:${m[0]=='in'?'flex-start':'flex-end'};margin-bottom:18px"><div style="max-width:78%;padding:18px 22px;border-radius:22px;font-size:32px;line-height:1.3;font-weight:600;${m[0]=='in'?'background:#2A3639':'background:#1D6F67'}">${m[1]}</div></div>`).join('')}
  ${s.cards.map(c=>`<div class="cc" style="display:flex;align-items:center;gap:16px;background:#F2F5F5;color:#0F1416;padding:20px 22px;margin-top:16px;font-size:30px;font-weight:800">${CHECK.replace('#2EC4B6','#0F8F84')}${c}</div>`).join('')}</div></div>`,
 anim:(a,$,s,t0)=>{$('.ti').style.opacity=pr(a,0,.4);const ph=$('.ph');ph.style.transform=`translateY(${(1-pr(a,0,.7))*500}px)`;
  const ts=s.chat_t||[.6,1.6,2.6];[...$.all('.mb')].forEach((e,i)=>{const k=back((a-ts[i])/.35);e.style.opacity=cl((a-ts[i])/.15);e.style.transform=`scale(${k})`;e.style.transformOrigin=i%2?'right bottom':'left bottom';});
  $('.tp').textContent=(a>ts[1]-.6&&a<ts[1])?'typing...':'online';
  const keys=s.card_words||[];[...$.all('.cc')].forEach((e,i)=>{const t=wt(keys[i]||'zz',t0,t0+3.6+i*.8)-t0;e.style.opacity=pr(a,t,.25);e.style.transform=`translateX(${(1-pr(a,t,.4))*300}px)`;});}};
B.clock={html:s=>`
 <svg class="q" style="left:190px;top:250px" width="700" height="700"><circle cx="350" cy="350" r="320" fill="none" stroke="rgba(242,245,245,.12)" stroke-width="4"/>
  ${[...Array(24)].map((_,i)=>`<line x1="350" y1="${i%6?42:30}" x2="350" y2="70" stroke="${i%6?'rgba(242,245,245,.35)':'#2EC4B6'}" stroke-width="${i%6?4:8}" transform="rotate(${i*15} 350 350)"/>`).join('')}
  <circle id="arc" cx="350" cy="350" r="290" fill="none" stroke="#2EC4B6" stroke-width="14" transform="rotate(-90 350 350)" stroke-dasharray="1822" stroke-dashoffset="1822"/>
  <line id="hand" x1="350" y1="350" x2="350" y2="110" stroke="#F2F5F5" stroke-width="8"/></svg>
 <div class="q orb big" style="left:190px;top:530px;width:700px;text-align:center;font-size:170px;color:#2EC4B6">24/7</div>
 ${s.msgs.map((m,i)=>`<div class="q pm card" style="left:${i%2?470:70}px;top:${990+i*110}px;padding:18px 24px;font-size:32px;font-weight:700;display:flex;gap:14px;align-items:center"><span style="color:#2EC4B6" class="orb">${m[0]}</span>${m[1]}</div>`).join('')}
 <div class="q h1 rq" style="left:70px;top:1300px;font-size:58px;width:940px;color:#2EC4B6">${s.question}</div>`,
 anim:(a,$,s,t0)=>{$('#hand').setAttribute('transform',`rotate(${a*260} 350 350)`);$('#arc').style.strokeDashoffset=1822*(1-eio(a/2.2));
  $('.big').style.transform=`scale(${back(a/.5)})`;
  [...$.all('.pm')].forEach((e,i)=>{const t=.5+i*.45;e.style.opacity=pr(a,t,.25);e.style.transform=`translateY(${(1-pr(a,t,.4))*40}px)`;});
  const tq=wt('ready|business',t0+1.5,t0+3)-t0;$('.rq').style.opacity=pr(a,tq-.3,.4);}};
B.network={html:s=>`
 <div class="q h1 ti" style="left:70px;top:250px;font-size:74px;width:940px">${s.title}</div>
 <svg class="q" style="left:0;top:500px" width="1080" height="860"><g id="ls">${s.nodes.map((n,i)=>{const an=-90+i*360/s.nodes.length;const x=540+330*Math.cos(an*Math.PI/180),y=420+330*Math.sin(an*Math.PI/180);return `<line x1="540" y1="420" x2="${x}" y2="${y}" stroke="#2EC4B6" stroke-width="4" stroke-dasharray="330" stroke-dashoffset="330"/><circle class="pu" r="9" fill="#F2F5F5" data-x="${x}" data-y="${y}"/>`}).join('')}</g></svg>
 ${s.nodes.map((n,i)=>{const an=-90+i*360/s.nodes.length;const x=540+330*Math.cos(an*Math.PI/180),y=920+330*Math.sin(an*Math.PI/180);return `<div class="q nd card" style="left:${x-110}px;top:${y-42}px;width:220px;height:84px;display:flex;align-items:center;justify-content:center;font-size:32px;font-weight:800">${n}</div>`}).join('')}
 <div class="q ce" style="left:430px;top:810px;width:220px;height:220px;background:#2EC4B6;display:flex;align-items:center;justify-content:center"><img src="${MARK.replace('reversed','reversed')}" style="width:130px;filter:brightness(0)"></div>`,
 anim:(a,$,s,t0)=>{$('.ti').style.opacity=pr(a,0,.4);$('.ce').style.transform=`scale(${back(a/.45)}) rotate(${(1-pr(a,0,.6))*-45}deg)`;
  [...$.all('#ls line')].forEach((l,i)=>l.style.strokeDashoffset=330*(1-eo((a-.3-i*.15)/.4)));
  [...$.all('.nd')].forEach((e,i)=>{e.style.transform=`scale(${back((a-.5-i*.15)/.35)})`;});
  [...$.all('.pu')].forEach((c,i)=>{const k=((a-1.1-i*.2)*0.9)%1;const on=a>1.1+i*.2;c.setAttribute('cx',540+(c.dataset.x-540)*k);c.setAttribute('cy',420+(c.dataset.y-420)*k);c.style.opacity=on?1:0;});}};
B.comment={html:s=>`
 <div class="q h1 ti" style="left:70px;top:250px;font-size:80px;width:940px">Comment <span style="color:#2EC4B6">${s.keyword}</span></div>
 <div class="q card" style="left:70px;top:470px;width:940px;padding:30px;display:flex;align-items:center;gap:22px">
  <div style="width:70px;height:70px;border-radius:50%;background:#2A3639"></div>
  <div style="flex:1;font-size:44px;font-weight:700"><span class="ty"></span><span class="cu" style="display:inline-block;width:4px;height:46px;background:#2EC4B6;vertical-align:middle;margin-left:4px"></span></div>
  <div class="sd orb" style="font-size:28px;color:#0F1416;background:#2EC4B6;padding:16px 22px">POST</div></div>
 <div class="q dm" style="left:70px;top:680px;width:940px">
  <div class="lbl" style="margin-bottom:18px">NEW MESSAGE</div>
  <div class="card" style="padding:28px;display:flex;gap:28px;align-items:center;border-color:#2EC4B6">
   <div style="width:150px;height:190px;background:#F2F5F5;position:relative">${'<div style="height:10px;background:#9FB1B5;margin:22px 20px 0"></div>'.repeat(4)}<div class="orb" style="position:absolute;bottom:0;left:0;right:0;background:#2EC4B6;color:#0F1416;text-align:center;font-size:26px;padding:8px">PDF</div></div>
   <div><div style="font-size:42px;font-weight:800">${s.file}</div><div style="font-size:32px;color:#C8D2D4;margin-top:12px">Free · sent to your DMs</div></div></div></div>`,
 anim:(a,$,s,t0)=>{$('.ti').style.opacity=pr(a,0,.4);$('.ti').style.transform=`translateY(${(1-pr(a,0,.5))*40}px)`;
  const tk=Math.min(.5,wt(s.keyword,t0,t0+.5)-t0);const n=Math.floor(cl((a-tk)/.6)*s.keyword.length);$('.ty').textContent=s.keyword.slice(0,n);
  $('.cu').style.opacity=(Math.floor(a*3)%2)?1:0;const tp=tk+.9;$('.sd').style.transform=`scale(${a>tp&&a<tp+.2?.9:1})`;
  const td=tp+.5;const d=$('.dm');d.style.opacity=pr(a,td,.3);d.style.transform=`translateY(${(1-pr(a,td,.5))*120}px)`;}};

const CUR=`<svg width="54" height="70" viewBox="0 0 54 70"><path d="M4 4 L4 56 L18 44 L28 66 L38 61 L28 40 L46 40 Z" fill="#F2F5F5" stroke="#0F1416" stroke-width="4"/></svg>`;
const lerpPath=(pts,a)=>{if(a<=pts[0][0])return pts[0];for(let i=1;i<pts.length;i++){if(a<pts[i][0]){const k=eio((a-pts[i-1][0])/(pts[i][0]-pts[i-1][0]));return [0,pts[i-1][1]+(pts[i][1]-pts[i-1][1])*k,pts[i-1][2]+(pts[i][2]-pts[i-1][2])*k];}}return pts[pts.length-1]};
B.cursorhook={html:s=>`
 ${[[90,330,420,300],[560,420,430,260],[200,760,520,280]].map((r,i)=>`<div class="q card wn" style="left:${r[0]}px;top:${r[1]}px;width:${r[2]}px;height:${r[3]}px;opacity:.5"><div style="height:34px;border-bottom:2px solid rgba(46,196,182,.25)"></div>${[.7,.5,.8].map(w=>`<div style="height:16px;width:${w*80}%;margin:22px 24px 0;background:rgba(242,245,245,.18)"></div>`).join('')}</div>`).join('')}
 <div class="q" style="left:70px;top:1080px;width:940px">${s.lines.map((l,i)=>`<div class="h1 ln" style="font-size:92px;margin-bottom:4px">${l}</div>`).join('')}</div>
 <div class="q rp" style="width:120px;height:120px;border:5px solid #2EC4B6;border-radius:50%;opacity:0"></div>
 <div class="q cu">${CUR}</div>`,
 anim:(a,$,s,t0)=>{[...$.all('.wn')].forEach((e,i)=>{const k=pr(a,i*.15,.5);e.style.opacity=.55*k;e.style.transform=`translateY(${(1-k)*80}px) scale(${.9+.1*k})`;});
  [...$.all('.ln')].forEach((e,i)=>{const k=pr(a,.3+i*.35,.45);e.style.opacity=k;e.style.clipPath=`inset(0 ${100-k*100}% 0 0)`;});
  const p=lerpPath([[0,1100,1800],[.6,760,500],[1.3,820,880],[2.1,560,1300]],a);const c=$('.cu');c.style.left=p[1]+'px';c.style.top=p[2]+'px';
  [[1.3,820,880],[2.1,560,1300]].forEach(([t,x,y],i)=>{if(a>t&&a<t+.6){const k=(a-t)/.6;const r=$('.rp');r.style.left=(x-60)+'px';r.style.top=(y-60)+'px';r.style.opacity=1-k;r.style.transform=`scale(${.3+k})`;}});
  const cl2=a>1.3&&a<1.45;c.style.transform=`scale(${cl2?.85:1})`;}};
B.inbox={html:s=>`
 <div class="q" style="left:70px;top:230px"><span class="tag">${s.tag}</span></div>
 <div class="q h1 ti" style="left:70px;top:300px;font-size:72px">${s.title}</div>
 <div class="q card" style="left:70px;top:440px;width:600px;height:760px;padding:24px">
  <div class="lbl" style="margin-bottom:20px">INBOX</div>
  ${s.mails.map((m,i)=>`<div class="ml" style="display:flex;align-items:center;gap:18px;padding:18px 0;border-bottom:2px solid rgba(242,245,245,.07)"><div style="width:52px;height:52px;background:#2A3639;flex-shrink:0"></div><div style="flex:1"><div style="font-size:28px;font-weight:700">${m}</div><div style="height:12px;width:80%;background:rgba(242,245,245,.15);margin-top:10px"></div></div><div class="sm" style="background:#2EC4B6;color:#0F1416;font-weight:800;font-size:20px;padding:8px 10px;display:flex;align-items:center;gap:4px">✓ DONE</div></div>`).join('')}
 </div>
 <div class="q pz" style="left:700px;top:440px;width:310px;height:360px;background:#2EC4B6;color:#0F1416;padding:30px">
  <div class="orb" style="font-size:24px;letter-spacing:.12em">COST</div><div class="orb pv" style="font-size:84px;line-height:1.1;margin-top:20px">$0.00</div><div style="font-size:28px;font-weight:700;margin-top:10px">per 1M input tokens</div></div>
 <div class="q fc" style="left:700px;top:830px;width:310px">${s.chips.map(c=>`<div class="fp card" style="padding:22px;margin-bottom:18px;font-size:38px;font-weight:800;color:#2EC4B6">${c}</div>`).join('')}</div>`,
 anim:(a,$,s,t0)=>{$('.ti').style.opacity=pr(a,0,.4);
  [...$.all('.ml')].forEach((e,i)=>{const t=.3+i*.25;e.style.opacity=pr(a,t,.3);e.style.transform=`translateX(${(1-pr(a,t,.4))*-120}px)`;const sm=e.querySelector('.sm');const ts=wt('everyday|business',t0,t0+1.6)-t0+i*.35;sm.style.transform=`scale(${back((a-ts)/.3)})`;});
  const tp=wt('dollar|costs',t0,t0+3)-t0;const pz=$('.pz');pz.style.transform=`translateX(${(1-pr(a,tp-.4,.5))*400}px)`;$('.pv').textContent='$'+(eio((a-tp)/.9)*s.price).toFixed(2);
  const tf=wt('faster',t0,t0+5)-t0;[...$.all('.fp')].forEach((e,i)=>{const t=tf+i*.4;e.style.opacity=pr(a,t,.25);e.style.transform=`translateY(${(1-pr(a,t,.4))*50}px)`;});}};
B.desktop={html:s=>`
 <div class="q" style="left:70px;top:230px"><span class="tag">${s.tag}</span></div>
 <div class="q h1 ti" style="left:70px;top:300px;font-size:72px">${s.title}</div>
 <div class="q card bub" style="left:70px;top:420px;width:940px;padding:24px 28px;font-size:34px;font-weight:700;border-color:#2EC4B6;display:flex;gap:16px;align-items:center"><span class="orb" style="color:#2EC4B6;font-size:24px">YOU</span><span class="bt"></span></div>
 <div class="q" style="left:70px;top:560px;width:940px;height:700px;background:#121A1C;border:2px solid #2A3639">
  <div class="q card" style="left:30px;top:30px;width:420px;height:300px"><div class="lbl" style="padding:16px 20px;font-size:18px">MAIL</div>${[0,1,2].map(i=>`<div class="mr" style="margin:12px 20px;padding:14px;background:#2A3639;font-size:24px;font-weight:700">New lead ${i+1}</div>`).join('')}</div>
  <div class="q card" style="left:480px;top:30px;width:430px;height:640px"><div class="lbl" style="padding:16px 20px;font-size:18px">CRM</div>${[0,1,2].map(i=>`<div class="cr" style="margin:14px 20px;padding:18px;background:#1D6F67;font-size:26px;font-weight:800;display:flex;justify-content:space-between"><span>Lead ${i+1}</span><span>✓</span></div>`).join('')}</div>
  <div class="q card" style="left:30px;top:360px;width:420px;height:310px"><div class="lbl" style="padding:16px 20px;font-size:18px">SHEET</div>${[...Array(4)].map((_,r)=>`<div style="display:flex;gap:8px;margin:10px 20px">${[...Array(4)].map(()=>`<div class="cel" style="flex:1;height:34px;background:rgba(242,245,245,.1)"></div>`).join('')}</div>`).join('')}</div>
 </div>
 <div class="q rp2" style="width:90px;height:90px;border:5px solid #2EC4B6;border-radius:50%;opacity:0"></div>
 <div class="q cu">${CUR}</div>`,
 anim:(a,$,s,t0)=>{$('.ti').style.opacity=pr(a,0,.4);$('.bub').style.opacity=pr(a,.2,.3);
  const n=Math.floor(cl((a-.3)/1.2)*s.ask.length);$('.bt').textContent=s.ask.slice(0,n);
  const T=1.7,D=.9;const pts=[[0,900,1500]];for(let i=0;i<3;i++){pts.push([T+i*D,330,710+i*76]);pts.push([T+i*D+.45,820,720+i*90]);}
  const p=lerpPath(pts,a);const c=$('.cu');c.style.left=p[1]+'px';c.style.top=p[2]+'px';
  [...$.all('.mr')].forEach((e,i)=>{const t=T+i*D;e.style.opacity=a>t+.2?.35:1;e.style.outline=(a>t&&a<t+.45)?'3px solid #2EC4B6':'none';});
  [...$.all('.cr')].forEach((e,i)=>{const t=T+i*D+.45;e.style.opacity=pr(a,t,.2);e.style.transform=`translateX(${(1-pr(a,t,.3))*40}px)`;});
  [...$.all('.cel')].forEach((e,i)=>{e.style.background=a>T+.3+i*.12?'rgba(46,196,182,.55)':'rgba(242,245,245,.1)';});
  let rip=null;for(let i=0;i<3;i++){[T+i*D,T+i*D+.45].forEach(t=>{if(a>t&&a<t+.4)rip=[t,lerpPath(pts,t)]});}
  const r=$('.rp2');if(rip){const k=(a-rip[0])/.4;r.style.left=(rip[1][1]-45)+'px';r.style.top=(rip[1][2]-45)+'px';r.style.opacity=1-k;r.style.transform=`scale(${.3+k})`;}else r.style.opacity=0;}};
B.timer={html:s=>`
 <div class="q h1 ti" style="left:70px;top:260px;font-size:80px;width:940px">${s.title}</div>
 <svg class="q" style="left:290px;top:430px" width="500" height="500"><circle cx="250" cy="250" r="220" fill="none" stroke="rgba(242,245,245,.1)" stroke-width="22"/><circle id="sw" cx="250" cy="250" r="220" fill="none" stroke="#2EC4B6" stroke-width="22" transform="rotate(-90 250 250)" stroke-dasharray="1382" stroke-dashoffset="1382"/><rect x="225" y="0" width="50" height="26" fill="#F2F5F5"/></svg>
 <div class="q orb mm" style="left:290px;top:610px;width:500px;text-align:center;font-size:120px">0:00</div>
 ${s.rows.map((r,i)=>`<div class="q rw" style="left:70px;top:${1000+i*150}px;width:940px"><div style="display:flex;justify-content:space-between;font-size:36px;font-weight:700;margin-bottom:12px"><span>${r[0]}</span><span class="orb rv" style="color:${i?'#2EC4B6':'#C8D2D4'}">${r[1]} min</span></div><div style="height:34px;background:rgba(242,245,245,.08)"><div class="rb" style="height:100%;width:0;background:${i?'#2EC4B6':'#5A6669'}"></div></div></div>`).join('')}`,
 anim:(a,$,s,t0)=>{$('.ti').style.opacity=pr(a,0,.4);const k=eio((a-.3)/1.6);$('#sw').style.strokeDashoffset=1382*(1-k*2/11);
  const sec=Math.round(k*120);$('.mm').textContent=Math.floor(sec/60)+':'+String(sec%60).padStart(2,'0');
  [...$.all('.rw')].forEach((e,i)=>{const t=.2+i*.5;e.style.opacity=pr(a,t,.3);e.querySelector('.rb').style.width=(eio((a-t)/1.4)*s.rows[i][1]/11*100)+'%';});}};
B.checklist={html:s=>`
 <div class="q h1 ti" style="left:70px;top:260px;font-size:80px;width:940px">${s.title}</div>
 <div class="q" style="left:70px;top:520px;width:940px">${s.items.map(it=>`<div class="ci card" style="display:flex;align-items:center;gap:28px;padding:30px 30px;margin-bottom:24px;font-size:44px;font-weight:700"><div class="bx" style="width:64px;height:64px;border:4px solid #2EC4B6;display:flex;align-items:center;justify-content:center;flex-shrink:0"></div><span class="tx">${it}</span></div>`).join('')}</div>
 <div class="q lbl nt" style="left:70px;top:1270px;font-size:30px">${s.note||"START WITH SIMPLE, LOW RISK TASKS"}</div>`,
 anim:(a,$,s,t0)=>{$('.ti').style.opacity=pr(a,0,.4);[...$.all('.ci')].forEach((e,i)=>{const t=.25+i*.5;e.style.opacity=pr(a,t,.3);e.style.transform=`translateX(${(1-pr(a,t,.4))*100}px)`;
  const done=a>t+.45;const bx=e.querySelector('.bx');bx.innerHTML=done?CHECK.replace('width="40" height="40"','width="50" height="50"'):'';bx.style.background=done?'rgba(46,196,182,.15)':'none';e.querySelector('.tx').style.opacity=done?.6:1;});
  const tn=wt(s.note_word||'simple',t0,t0+2.4)-t0;$('.nt').style.opacity=pr(a,tn,.4);}};
B.alert={html:s=>`
 <div class="q" style="left:70px;top:230px"><span class="tag" style="background:#E8A33D">${s.tag}</span></div>
 <div class="q h1 ti" style="left:70px;top:300px;font-size:70px;width:940px">${s.title}</div>
 <svg class="q" style="left:0;top:470px" width="1080" height="820"><g id="lk"></g>
  <rect x="380" y="300" width="320" height="200" fill="#162024" stroke="#2EC4B6" stroke-width="4"/><text x="540" y="390" text-anchor="middle" font-family="Orbitron" font-weight="700" font-size="28" fill="#2EC4B6">ASSIGNED</text><text x="540" y="430" text-anchor="middle" font-family="Orbitron" font-weight="700" font-size="28" fill="#2EC4B6">TASK</text>
  ${[...Array(6)].map(()=>`<circle class="ag" r="26" fill="#F2F5F5"/>`).join('')}
  <path class="tri" d="M540 30 L620 170 L460 170 Z" fill="none" stroke="#E8A33D" stroke-width="10"/><text class="tri" x="540" y="150" text-anchor="middle" font-family="Orbitron" font-weight="700" font-size="76" fill="#E8A33D">!</text></svg>
 <div class="q orb st" style="left:300px;top:1110px;width:480px;text-align:center;font-size:84px;color:#E8A33D;border:8px solid #E8A33D;padding:10px 0">PAUSED</div>`,
 anim:(a,$,s,t0)=>{$('.ti').style.opacity=pr(a,0,.4);const tr=[...$.all('.tri')];tr.forEach(e=>{e.style.opacity=.6+.4*Math.sin(a*8)});
  const drift=eio((a-1.4)/2.2);let lk='';[...$.all('.ag')].forEach((c,i)=>{const an=a*1.4+i*Math.PI/3;const r=170+drift*(220+i*30);const x=540+r*Math.cos(an+drift*i*.6),y=400+r*.72*Math.sin(an+drift*i*.6);c.setAttribute('cx',x);c.setAttribute('cy',y);c.style.opacity=pr(a,.2+i*.08,.3);
   lk+=`<line x1="540" y1="400" x2="${x}" y2="${y}" stroke="${drift>.3?'#E8A33D':'#2EC4B6'}" stroke-width="3" stroke-dasharray="10 10" opacity=".6"/>`;});$('#lk').innerHTML=lk;
  const tp=wt('paused',t0,t0+2)-t0+.4;const st=$('.st');st.style.opacity=pr(a,tp,.15);st.style.transform=`rotate(-8deg) scale(${1.6-.6*eo((a-tp)/.3)})`;}};
B.shields={html:s=>`
 <div class="q h1 ti" style="left:70px;top:260px;font-size:78px;width:940px">${s.title}</div>
 ${s.cards.map((c,i)=>`<div class="q sh card" style="left:70px;top:${500+i*270}px;width:940px;height:230px;display:flex;align-items:center;gap:40px;padding:0 44px;border-color:#2EC4B6">
  <div style="width:130px;height:130px;background:#2EC4B6;display:flex;align-items:center;justify-content:center;flex-shrink:0"><svg width="80" height="80" viewBox="0 0 80 80" fill="none" stroke="#0F1416" stroke-width="7">${[`<rect x="16" y="8" width="48" height="64"/><line x1="26" y1="28" x2="54" y2="28"/><line x1="26" y1="42" x2="54" y2="42"/><line x1="26" y1="56" x2="44" y2="56"/>`,`<path d="M10 60 A30 30 0 0 1 70 60"/><line x1="40" y1="60" x2="56" y2="34"/>`,`<path d="M6 40 Q40 8 74 40 Q40 72 6 40 Z"/><circle cx="40" cy="40" r="10"/>`][i]}</svg></div>
  <div><div style="font-size:56px;font-weight:800">${c[0]}</div><div style="font-size:32px;color:#C8D2D4;margin-top:8px">${c[1]}</div></div></div>`).join('')}`,
 anim:(a,$,s,t0)=>{$('.ti').style.opacity=pr(a,0,.4);const keys=s.keys||['rules','limits','review'];[...$.all('.sh')].forEach((e,i)=>{const t=wt(keys[i],t0,t0+.6+i*.6)-t0-.1;e.style.opacity=pr(a,t,.25);e.style.transform=`translateX(${(1-pr(a,t,.45))*-200}px)`;});}};

// ---- added 26 Dec 2026: wavehook, mixer, donut, spike ----
B.wavehook={html:s=>`
 <div class="q" id="wv" style="left:70px;top:330px;width:940px;height:420px;display:flex;align-items:center;gap:10px">${[...Array(36)].map(()=>`<i class="wb" style="display:block;flex:1;height:20px;background:#2EC4B6"></i>`).join('')}</div>
 <div class="q orb pl" style="left:440px;top:440px;width:200px;height:200px;background:#E8A33D;color:#0F1416;display:flex;align-items:center;justify-content:center;font-size:90px">&#9654;</div>
 <div class="q" style="left:70px;top:830px;width:940px">${s.lines.map((l,i)=>`<div class="h1 kw" style="font-size:96px;margin-bottom:6px">${l}</div>`).join('')}</div>
 <div class="q lbl tm" style="left:70px;top:1330px;font-size:30px">00:00 / 00:30</div>`,
 anim:(a,$,s,t0)=>{[...$.all('.wb')].forEach((e,i)=>{const on=pr(a,i*.02,.3);const h=30+Math.abs(Math.sin(a*6+i*.7)*Math.cos(a*2.3+i*.3))*360*on;e.style.height=h+'px';e.style.opacity=.35+.65*on;e.style.background=(i/36)<cl(a/3.6)?'#2EC4B6':'rgba(242,245,245,.25)';});
  const pl=$('.pl');pl.style.transform=`scale(${back((a-.15)/.45)}) rotate(${(1-pr(a,.15,.5))*-90}deg)`;pl.style.opacity=a<2.4?1:1-pr(a,2.4,.3);
  [...$.all('.kw')].forEach((e,i)=>{const k=pr(a,.35+i*.3,.4);e.style.opacity=k;e.style.transform=`translateY(${(1-k)*70}px)`;e.style.clipPath=`inset(0 0 ${100-k*100}% 0)`;});
  const sec=Math.min(30,Math.floor(a*8));$('.tm').textContent='00:'+String(sec).padStart(2,'0')+' / 00:30';}};
B.mixer={html:s=>`
 <div class="q" style="left:70px;top:230px"><span class="tag">${s.tag}</span></div>
 <div class="q h1 ti" style="left:70px;top:300px;font-size:70px;width:940px">${s.title}</div>
 <div class="q card pb" style="left:70px;top:430px;width:940px;padding:26px 30px;font-size:34px;font-weight:600;display:flex;gap:16px;align-items:center"><span class="orb" style="color:#2EC4B6;font-size:22px">PROMPT</span><span class="pt"></span><span class="cu2" style="display:inline-block;width:4px;height:40px;background:#2EC4B6"></span></div>
 <div class="q" style="left:70px;top:590px;width:940px">${s.tracks.map((t,i)=>`<div class="tr" style="display:flex;align-items:center;gap:20px;margin-bottom:22px"><div style="width:250px;font-size:32px;font-weight:800">${t}</div><div style="flex:1;height:110px;background:#121A1C;border:2px solid #2A3639;position:relative;overflow:hidden"><div class="clip" style="position:absolute;left:${[0,8,20,40][i]}%;top:12px;bottom:12px;width:0;background:${i==2?'#E8A33D':'#1D6F67'};display:flex;align-items:center;gap:4px;padding:0 8px;overflow:hidden">${[...Array(40)].map((_,k)=>`<i style="display:block;width:6px;flex-shrink:0;height:${20+Math.abs(Math.sin(k*1.7+i))*60}px;background:rgba(242,245,245,.75)"></i>`).join('')}</div></div></div>`).join('')}
  <div class="q ph2" style="top:0;width:4px;height:${s.tracks.length*132}px;background:#F2F5F5;left:270px"></div></div>
 <div class="q orb ns" style="left:240px;top:1180px;width:600px;text-align:center;font-size:62px;color:#E8A33D;border:7px solid #E8A33D;padding:14px 0">NO STUDIO</div>`,
 anim:(a,$,s,t0)=>{$('.ti').style.opacity=pr(a,0,.4);$('.pb').style.opacity=pr(a,.15,.3);
  const n=Math.floor(cl((a-.3)/1.6)*s.prompt.length);$('.pt').textContent=s.prompt.slice(0,n);$('.cu2').style.opacity=(Math.floor(a*3)%2)?1:0;
  const keys=['effects','ambience','music','speech'];[...$.all('.tr')].forEach((e,i)=>{const t=wt(keys[i],t0,t0+2+i*.6)-t0;e.style.opacity=.35+.65*pr(a,t-.1,.25);e.querySelector('.clip').style.width=(eio((a-t)/.9)*[70,80,60,55][i])+'%';});
  const tf=wt('effects',t0,t0+2)-t0;$('.ph2').style.left=(270+cl((a-tf)/6)*670)+'px';$('.ph2').style.opacity=a>tf?1:0;
  const tn=wt('without|studio',t0+5,t0+7)-t0;const ns=$('.ns');ns.style.opacity=pr(a,tn-.2,.15);ns.style.transform=`rotate(-6deg) scale(${1.6-.6*eo((a-tn+.2)/.3)})`;}};
B.donut={html:s=>`
 <div class="q" style="left:70px;top:230px"><span class="tag">${s.tag}</span></div>
 <div class="q h1 ti" style="left:70px;top:300px;font-size:72px;width:940px">${s.title}</div>
 <svg class="q" style="left:190px;top:470px" width="700" height="700"><circle cx="350" cy="350" r="270" fill="none" stroke="rgba(242,245,245,.1)" stroke-width="70"/>
  <circle id="dn" cx="350" cy="350" r="270" fill="none" stroke="#2EC4B6" stroke-width="70" transform="rotate(-90 350 350)" stroke-dasharray="1696" stroke-dashoffset="1696"/></svg>
 <div class="q orb pc2" style="left:190px;top:720px;width:700px;text-align:center;font-size:150px;color:#2EC4B6">0%</div>
 <div class="q lbl" style="left:70px;top:1190px;width:940px;text-align:center;font-size:28px">OF FRONTIER MODEL COST</div>
 <div class="q" style="left:70px;top:1250px;width:940px;display:flex;gap:20px">${s.chips.map(c=>`<div class="dc2 card" style="flex:1;padding:22px;font-size:34px;font-weight:800;text-align:center">${c}</div>`).join('')}</div>`,
 anim:(a,$,s,t0)=>{$('.ti').style.opacity=pr(a,0,.4);const tc=wt('forty|percent|cost',t0,t0+2)-t0;const k=eio((a-Math.min(tc,1.2)+.4)/1.4);
  $('#dn').style.strokeDashoffset=1696*(1-k*s.value/100);$('.pc2').textContent=Math.round(k*s.value)+'%';$('.pc2').style.transform=`scale(${.7+.3*back((a-.2)/.5)})`;
  [...$.all('.dc2')].forEach((e,i)=>{const t=.4+i*.35;e.style.opacity=pr(a,t,.3);e.style.transform=`translateY(${(1-pr(a,t,.4))*80}px)`;});}};
B.spike={html:s=>`
 <div class="q" style="left:70px;top:230px"><span class="tag" style="background:#E8A33D">${s.tag}</span></div>
 <div class="q h1 ti" style="left:70px;top:300px;font-size:70px;width:940px">${s.title}</div>
 <div class="q orb ct2" style="left:70px;top:420px;font-size:170px;color:#E8A33D;line-height:1">+0%</div>
 <div class="q lbl" style="left:76px;top:610px;font-size:26px">${s.label}</div>
 <svg class="q" style="left:70px;top:680px" width="940" height="560"><g stroke="rgba(242,245,245,.1)">${[0,1,2,3,4].map(i=>`<line x1="0" x2="940" y1="${20+i*120}" y2="${20+i*120}"/>`).join('')}</g>
  <path id="sp" d="M0 500 L120 496 L240 492 L360 488 L480 470 L600 420 L700 330 L780 210 L860 90 L930 24" fill="none" stroke="#E8A33D" stroke-width="10"/><circle id="sd" r="18" fill="#E8A33D"/>
  <text x="0" y="550" fill="#C8D2D4" font-family="Orbitron" font-size="24">1 DEC</text><text x="940" y="550" text-anchor="end" fill="#C8D2D4" font-family="Orbitron" font-size="24">NOW</text></svg>
 ${s.chips.map((c,i)=>`<div class="q sc2 card" style="left:${70+i*320}px;top:1270px;width:300px;padding:20px;font-size:30px;font-weight:800;text-align:center;border-color:#E8A33D">${c}</div>`).join('')}`,
 init:$=>{const p=$('#sp');const L=p.getTotalLength();p.style.strokeDasharray=L;p.dataset.L=L;},
 anim:(a,$,s,t0)=>{$('.ti').style.opacity=pr(a,0,.4);const tk=wt('thousand|percent|response',t0,t0+2.5)-t0;const k=eio((a-tk+.6)/2.2);
  const p=$('#sp');p.style.strokeDashoffset=p.dataset.L*(1-k);const pt=p.getPointAtLength(p.dataset.L*k);$('#sd').setAttribute('cx',pt.x);$('#sd').setAttribute('cy',pt.y);$('#sd').style.opacity=k>0?1:0;
  $('.ct2').textContent='+'+Math.round(Math.pow(k,2.2)*s.value).toLocaleString('en-US')+'%';$('.ct2').style.transform=`translateX(${Math.sin(a*40)*(k>.95&&k<1?4:0)}px)`;
  const th=wt('hackers|AI',t0+1.5,t0+4)-t0;[...$.all('.sc2')].forEach((e,i)=>{const t=th+i*.3;e.style.opacity=pr(a,t,.25);e.style.transform=`scale(${back((a-t)/.35)})`;});}};

B.router={html:s=>`
 <div class="q" style="left:70px;top:230px"><span class="tag">${s.tag}</span></div>
 <div class="q h1 ti" style="left:70px;top:300px;font-size:68px;width:940px">${s.title}</div>
 <div class="q gw card" style="left:290px;top:560px;width:500px;height:130px;border:4px solid #2EC4B6;display:flex;flex-direction:column;align-items:center;justify-content:center"><div class="lbl" style="font-size:20px">AUTO ROUTING</div><div class="orb gr" style="font-size:34px;margin-top:8px">RATING REQUEST</div></div>
 ${[0,1,2,3].map(i=>`<div class="q ln" style="left:${70+i*240}px;top:780px;width:220px;height:400px;border:2px solid rgba(242,245,245,.14);background:rgba(22,32,36,.6)"><div style="position:absolute;left:0;right:0;bottom:0;height:70px;border-top:2px solid rgba(46,196,182,.35);display:flex;flex-direction:column;align-items:center;justify-content:center"><div style="font-weight:800;font-size:28px">${s.tiers[i]}</div><div class="orb" style="font-size:20px;color:${i==3?'#E8A33D':'#2EC4B6'}">${'$'.repeat(i+1)}</div></div></div>`).join('')}
 <svg class="q" style="left:0;top:690px" width="1080" height="90">${[0,1,2,3].map(i=>`<path class="wire" d="M540 0 C 540 50, ${180+i*240} 40, ${180+i*240} 90" fill="none" stroke="rgba(46,196,182,.35)" stroke-width="4"/>`).join('')}</svg>
 ${s.reqs.map((r,k)=>`<div class="q rq" style="width:200px;padding:12px 10px;text-align:center;font-size:24px;font-weight:700;background:${r[1]==3?'#E8A33D':'#2EC4B6'};color:#0F1416;opacity:0">${r[0]}</div>`).join('')}
 <div class="q bl" style="left:70px;top:1220px;width:940px"><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px"><span class="lbl" style="font-size:24px">YOUR AI BILL</span><span class="orb ar" style="font-size:30px;color:#2EC4B6">&#9660;</span></div><div style="height:30px;background:rgba(242,245,245,.08)"><div class="bf2" style="height:100%;width:100%;background:#E8A33D"></div></div></div>`,
 anim:(a,$,s,t0)=>{$('.ti').style.opacity=pr(a,0,.4);const g=$('.gw');g.style.transform=`scale(${back((a-.2)/.45)})`;
  [...$.all('.ln')].forEach((e,i)=>{e.style.opacity=pr(a,.4+i*.12,.3);});
  const cnt=[0,0,0,0];let busy=false;
  [...$.all('.rq')].forEach((e,k)=>{const r=s.reqs[k],t=(s.req_t0||1.0)+k*(s.req_gap||.75);const p1=eio((a-t)/.3),p2=eio((a-t-.35)/.5);
   const lx=70+r[1]*240+10,ly=1090-cnt[r[1]]*62;let x=440,y=430;
   if(p2>0){x=440+(lx-440)*p2;y=600+(ly-600)*p2;}else{y=430+170*p1;}
   if(a>t&&a<t+.6)busy=true;
   e.style.left=x+'px';e.style.top=y+'px';e.style.opacity=cl((a-t)/.15)*(p1>0.9&&p2<0.1?0.25:1);if(a>t)cnt[r[1]]++;});
  $('.gr').textContent=busy?'RATING REQUEST':'READY';
  const tb=wt('bill',t0,t0+9)-t0;const kb=eio((a-tb+.3)/1.0);$('.bf2').style.width=(100-kb*55)+'%';$('.bf2').style.background=kb>.5?'#2EC4B6':'#E8A33D';
  $('.bl').style.opacity=pr(a,1,.4);$('.ar').style.transform=`translateY(${kb*Math.abs(Math.sin(a*5))*10}px)`;}};
B.verdict={html:s=>`
 <div class="q" style="left:70px;top:230px"><span class="tag">${s.tag}</span></div>
 <div class="q h1 ti" style="left:70px;top:300px;font-size:68px;width:940px">${s.title}</div>
 <div class="q dk2" style="left:70px;top:440px;width:440px;height:600px;background:#F2F5F5;padding:40px 44px">
  <div class="orb" style="color:#0F1416;font-size:20px;letter-spacing:.12em;margin-bottom:26px">${s.doc}</div>
  ${[1,.9,.75,1,.6,.95,.8,1,.7,.85].map((k,i)=>`<div style="position:relative;height:16px;width:${k*100}%;background:#9FB1B5;margin-bottom:28px"><div class="hl" data-i="${i}" style="position:absolute;left:-6px;top:-8px;bottom:-8px;width:0;background:rgba(232,163,61,.75)"></div></div>`).join('')}
 </div>
 <div class="q orb st" style="left:90px;top:680px;width:400px;text-align:center;font-size:44px;color:#E8A33D;border:6px solid #E8A33D;padding:12px 0;background:rgba(15,20,22,.85);opacity:0">${s.stamp}</div>
 <div class="q vd card" style="left:550px;top:440px;width:460px;height:600px;border:3px solid #2EC4B6;padding:40px 36px">
  <div class="lbl" style="font-size:22px">VERDICT</div>
  <div class="orb ym" style="font-size:96px;color:#2EC4B6;margin-top:30px;line-height:1">0</div>
  <div style="font-size:34px;font-weight:700;margin-top:10px">${s.unit}</div>
  <div class="ap" style="margin-top:50px;font-size:36px;font-weight:800;display:flex;gap:14px;align-items:center">${CHECK}${s.plus}</div>
  <svg class="q" style="left:150px;top:420px" width="160" height="150"><g class="gv"><rect x="20" y="20" width="110" height="44" fill="#2EC4B6" transform="rotate(-30 75 42)"/><rect x="66" y="50" width="16" height="90" fill="#2EC4B6" transform="rotate(-30 75 42)"/></g><rect x="0" y="134" width="160" height="14" fill="#F2F5F5"/></svg>
 </div>
 <div class="q ru" style="left:70px;top:1090px;width:940px;background:#2EC4B6;color:#0F1416;padding:28px 34px;font-size:42px;font-weight:800;line-height:1.15">${s.rule}</div>`,
 anim:(a,$,s,t0)=>{$('.ti').style.opacity=pr(a,0,.4);const d=$('.dk2');d.style.opacity=pr(a,.1,.3);d.style.transform=`translateY(${(1-pr(a,.1,.5))*80}px)`;
  const th=wt('unchecked|false',t0,t0+3)-t0;[...$.all('.hl')].forEach((e,i)=>{if([1,3,5,7].includes(i)){const k=eio((a-th-[1,3,5,7].indexOf(i)*.25)/.35);e.style.width=(k*104)+'%';}});
  const ts=wt('unchecked',t0,t0+3)-t0;const st=$('.st');st.style.opacity=pr(a,ts,.12);st.style.transform=`rotate(-8deg) scale(${1.7-.7*eo((a-ts)/.3)})`;
  const tv=wt('apologise|pay',t0,t0+5)-t0;const v=$('.vd');v.style.transform=`translateX(${(1-eo((a-tv+.5)/.5))*560}px)`;
  const ty=wt('ten|thousand|yuan',t0,t0+6)-t0;const ky=eio((a-ty)/1.0);$('.ym').textContent=Math.round(ky*s.amount).toLocaleString('en-US');
  $('.ap').style.opacity=pr(a,tv+.3,.3);const gk=Math.max(0,Math.sin(cl((a-ty-.6)/.5)*Math.PI));$('.gv').style.transform=`rotate(${-gk*25}deg)`;$('.gv').style.transformOrigin='75px 140px';
  const tr=wt('blame',t0,t0+8)-t0;const r=$('.ru');r.style.opacity=pr(a,tr,.3);r.style.clipPath=`inset(0 ${100-eo((a-tr)/.5)*100}% 0 0)`;}};
B.terminal={html:s=>`
 <div class="q" style="left:70px;top:230px"><span class="tag" style="background:#E8A33D">${s.tag}</span></div>
 <div class="q h1 ti" style="left:70px;top:300px;font-size:66px;width:940px">${s.title}</div>
 <div class="q lb" style="left:70px;top:410px;width:940px"><div class="lbl" style="font-size:22px;margin-bottom:14px">${s.board}</div>
  ${[1,2,3,4,5,6].map(i=>`<div class="rw" style="display:flex;align-items:center;gap:20px;height:62px;margin-bottom:8px;background:#162024;padding:0 22px;border-left:6px solid #2A3639"><span class="orb" style="font-size:26px;color:#C8D2D4;width:60px">${String(i).padStart(2,'0')}</span><span style="flex:1;font-size:30px;font-weight:700">${s.rows[i-1]}</span><span class="fl orb" style="font-size:20px;background:#E8A33D;color:#0F1416;padding:6px 12px;opacity:0">MALWARE</span></div>`).join('')}</div>
 <div class="q tw card" style="left:70px;top:900px;width:940px;height:440px;background:#0A0E10;border-color:#2A3639">
  <div style="height:46px;border-bottom:2px solid #2A3639;display:flex;gap:12px;align-items:center;padding-left:20px">${'<i style="width:14px;height:14px;background:#2A3639"></i>'.repeat(3)}<span class="lbl" style="font-size:16px;margin-left:16px;color:#C8D2D4">TERMINAL</span></div>
  <div style="padding:24px 28px;font-family:Orbitron;font-size:26px;line-height:1.7">${s.term.map((l,i)=>`<div class="tl" style="color:${l[1]?'#E8A33D':'#F2F5F5'};white-space:nowrap;overflow:hidden"></div>`).join('')}<span class="cu3" style="display:inline-block;width:14px;height:30px;background:#2EC4B6"></span></div>
 </div>`,
 anim:(a,$,s,t0)=>{$('.ti').style.opacity=pr(a,0,.4);$('.lb').style.opacity=pr(a,.2,.4);
  [...$.all('.rw')].forEach((e,i)=>{const t=.3+i*.12;e.style.opacity=pr(a,t,.3);e.style.transform=`translateX(${(1-pr(a,t,.4))*80}px)`;});
  const tm=wt('malware',t0,t0+5)-t0;[...$.all('.rw')].forEach((e,i)=>{const t=tm+i*.22;const on=a>t;e.style.borderLeftColor=on?'#E8A33D':'#2A3639';const f=e.querySelector('.fl');f.style.opacity=pr(a,t,.1);f.style.transform=`scale(${back((a-t)/.3)})`;});
  const tt=wt(s.term_word||'One|hidden',t0+1.5,t0+7)-t0;const w=$('.tw');w.style.opacity=pr(a,tt-.6,.3);w.style.transform=`translateY(${(1-pr(a,tt-.6,.4))*80}px)`;
  let c=tt-.3;[...$.all('.tl')].forEach((e,i)=>{const L=s.term[i][0];const d=L.length*.035;const n=Math.floor(cl((a-c)/d)*L.length);e.textContent=n>0?L.slice(0,n):'';c+=d+.25;});
  $('.cu3').style.opacity=(Math.floor(a*3)%2)?1:0;}};

const ELS=SC.map((s,i)=>{const d=document.createElement('div');d.className='sc';d.innerHTML=B[s.type].html(s);root.appendChild(d);
 const $=q=>d.querySelector(q);$.all=q=>d.querySelectorAll(q);if(B[s.type].init)B[s.type].init($);return {d,$};});
const groups=[];let g=[];W.forEach((w,i)=>{g.push(i);if(g.length>=4||/[.,?!]$/.test(w.w)){groups.push(g);g=[]}});if(g.length)groups.push(g);
const cap=document.getElementById('cap');
window.render=function(t){
 document.getElementById('bar').style.width=(1080*t/DUR)+'px';
 document.getElementById('bg').style.transform=`translate(${(t*12)%90}px,${(t*8)%90}px)`;
 document.getElementById('glow').style.transform=`translate(${Math.sin(t*.4)*120}px,${Math.cos(t*.3)*160}px)`;
 let cur=0;ST.forEach((s,i)=>{if(t>=s)cur=i});
 ELS.forEach((e,i)=>{e.d.style.visibility=i===cur?'visible':'hidden'; if(i===cur)B[SC[i].type].anim(t-ST[i],e.$,SC[i],ST[i]);});
 // wipe across each boundary: teal bar then dark bar, scene swaps while covered
 let wx=-2600, wx2=-2600;ST.forEach((s,i)=>{if(i===0)return;const k=(t-(s-.28))/.56;if(k>=0&&k<=1){const e=eio(k);wx=-1500+e*3100;wx2=-1700+e*3100;}});
 document.getElementById('wipe').style.left=wx+'px';document.getElementById('wipe2').style.left=(wx2-200)+'px';
 let gi=groups.findIndex(gr=>t>=W[gr[0]].s-0.05&&t<=W[gr[gr.length-1]].e+0.25);
 cap.innerHTML=gi<0?'':groups[gi].map(i=>`<span class="${t>=W[i].s-0.03?'on':''} ${t>=W[i].s-0.03&&t<=W[i].e+0.05?'now':''}">${esc(W[i].w)}</span>`).join(' ');
};
render(0);
</script></body></html>"""
PAGE = PAGE.replace("__FONTS__", FONTS).replace("__LOGO__", LOGO).replace("__PLAN__", json.dumps(plan)).replace("__DUR__", str(dur)).replace("__MARK__", MARK)
open(OUT + "/motion.html", "w").write(PAGE)

ONLY = os.environ.get("ONLY")  # comma list of seconds to render as stills only
async def frames():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--allow-file-access-from-files"])
        pg = await b.new_page(viewport={"width": 1080, "height": 1920})
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto("file://" + OUT + "/motion.html"); await pg.wait_for_timeout(1200)
        if errs: print("JS errors:", errs); sys.exit(1)
        if ONLY:
            for s in ONLY.split(","):
                await pg.evaluate(f"render({float(s)})"); await pg.screenshot(path=f"{OUT}/still-{s}.jpg", type="jpeg", quality=85)
            await b.close(); return 0
        n = int(dur * FPS)
        for i in range(n):
            await pg.evaluate(f"render({i / FPS})")
            await pg.screenshot(path=f"{OUT}/frames/f{i:05d}.jpg", type="jpeg", quality=88)
        if errs: print("JS errors:", errs)
        await b.close(); return n
n = asyncio.run(frames())
if ONLY: sys.exit(0)

sr = 44100; N = int(dur * sr)
chords = [[220.0, 277.18, 329.63], [196.0, 246.94, 293.66], [174.61, 220.0, 261.63], [196.0, 246.94, 329.63]]
beat = 60 / 96; buf = bytearray()
for i in range(N):
    tt = i / sr; c = chords[int(tt / (beat * 8)) % 4]
    pad = sum(math.sin(2 * math.pi * f * tt) for f in c) * .05
    ph = tt % beat; kick = math.sin(2 * math.pi * (55 + 80 * math.exp(-ph * 30)) * ph) * math.exp(-ph * 10) * .25
    hat = (((i * 1103515245 + 12345) >> 8) % 2000 / 1000 - 1) * math.exp(-((tt + beat / 2) % beat) * 60) * .05
    env = min(1, tt / 1.0, (dur - tt) / 1.2)
    buf += struct.pack("<h", int(max(-1, min(1, (pad + kick + hat) * env)) * 30000))
with wave.open(OUT + "/music.wav", "w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(bytes(buf))
# whoosh on each scene wipe
wh = bytearray(N * 2)
import array; arr = array.array("h", bytes(N * 2))
for s in plan["starts"][1:]:
    i0 = int((s - .28) * sr)
    for j in range(int(.5 * sr)):
        if 0 <= i0 + j < N:
            x = j / (.5 * sr); amp = math.sin(math.pi * x) ** 2 * .18
            arr[i0 + j] = int(max(-1, min(1, ((((i0 + j) * 1103515245 + 12345) >> 9) % 2000 / 1000 - 1) * amp)) * 30000)
with wave.open(OUT + "/whoosh.wav", "w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(arr.tobytes())

subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", OUT + "/frames/f%05d.jpg", "-i", VOICE, "-i", OUT + "/music.wav", "-i", OUT + "/whoosh.wav",
                "-filter_complex", f"[1:a]aresample=44100,adelay={int(LEAD*1000)}|{int(LEAD*1000)}[v];[2:a]volume=0.16[m];[3:a]lowpass=f=3000,volume=0.5[x];[v][m][x]amix=inputs=3:duration=longest:dropout_transition=0:normalize=0,loudnorm=I=-14:TP=-1.5[a]",
                "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
                "-shortest", "-movflags", "+faststart", OUT + "/motion.mp4"], check=True)
print("video", OUT + "/motion.mp4", round(dur, 1), "s", n, "frames")
