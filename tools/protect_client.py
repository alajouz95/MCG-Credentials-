#!/usr/bin/env python3
"""Password-protect a client web build (an index.html plus its local scripts) for thisismcg.com/clients/.

The whole build is compressed and encrypted (AES-256-GCM, key from the password with PBKDF2-SHA256,
600,000 rounds), so the files published in this public repo can't be read without the password.
The client opens the page, types the password, and the build is decrypted in their browser.

Usage:
  KZ_PASSWORD='the-password' python3 tools/protect_client.py <build folder> clients/<slug> "<Page name>"
The password is read from the environment so it never lands in shell history or the repo.
Add KZ_NO_BLOOM=1 to switch off the three.js bloom (glow) pass. On some Mac graphics chips a single bad
pixel gets spread by bloom into a large black block, so builds that show that get it switched off.
"""
import base64, gzip, html, json, os, re, secrets, sys
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

ITER = 600_000


def build_payload(src):
    page = open(os.path.join(src, 'index.html'), encoding='utf-8').read()
    title = re.search(r'<title>(.*?)</title>', page, re.S)
    head = re.search(r'<head[^>]*>(.*?)</head>', page, re.S).group(1)
    body = re.search(r'<body[^>]*>(.*)</body>', page, re.S).group(1)
    head_css = ''.join(re.findall(r'<style[^>]*>.*?</style>', head, re.S))
    scripts = []
    for m in re.finditer(r'<script([^>]*)>(.*?)</script>', body, re.S):
        attrs, inline = m.group(1), m.group(2)
        srcm = re.search(r'src="([^"]+)"', attrs)
        if srcm:
            path = os.path.join(src, srcm.group(1))
            if re.match(r'https?://', srcm.group(1)) or not os.path.isfile(path):
                sys.exit(f'Script not bundled (external or missing): {srcm.group(1)}')
            scripts.append(open(path, encoding='utf-8').read())
        elif inline.strip():
            scripts.append(inline)
    body = re.sub(r'<script[^>]*>.*?</script>', '', body, flags=re.S)
    return {'title': html.unescape(title.group(1).strip()) if title else '', 'head': head_css, 'body': body, 'scripts': scripts}


BLOOM = re.compile(r'\w+\.addPass\(new \w+\(new \w+\(256,256\),[\d.]+,[\d.]+,[\d.]+\)\);')


def drop_bloom(payload):
    code = [i for i, js in enumerate(payload['scripts']) if 'addPass(' in js]  # skip the big model files
    hits = sum(len(BLOOM.findall(payload['scripts'][i])) for i in code)
    if hits != 1:
        sys.exit(f'Expected one bloom pass to switch off, found {hits}.')
    for i in code:
        payload['scripts'][i] = BLOOM.sub('', payload['scripts'][i])
    return payload


def encrypt(data, password):
    salt, iv = secrets.token_bytes(16), secrets.token_bytes(12)
    key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITER).derive(password.encode())
    return salt, iv, AESGCM(key).encrypt(iv, data, None)


LOCK_PAGE = '''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>__NAME__ · Private preview</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700&display=swap" rel="stylesheet">
<style id="lock-css">
:root{--navy:#071630;--ink:#F6F8FB;--mist:rgba(246,248,251,.7);--line:rgba(246,248,251,.16);--blue:#1FA7E0;--sky:#7FD0F0;--pink:#E94C97}
*{box-sizing:border-box;margin:0;padding:0}
html,body{height:100%}
body{min-height:100%;display:grid;place-items:center;padding:24px 16px;font-family:Montserrat,system-ui,sans-serif;color:var(--ink);background:radial-gradient(70% 60% at 15% 0%,rgba(31,167,224,.2),transparent 70%),radial-gradient(60% 50% at 100% 100%,rgba(233,76,151,.14),transparent 70%),var(--navy)}
.lk{width:100%;max-width:440px}
.lk img{height:34px;display:block}
.kk{display:flex;align-items:center;gap:12px;margin-top:40px;font-weight:700;font-size:11px;letter-spacing:.22em;text-transform:uppercase;color:var(--sky)}
.kk::before{content:"";width:32px;height:2px;background:linear-gradient(90deg,var(--blue),var(--pink))}
h1{margin-top:14px;font-weight:700;font-size:clamp(28px,7vw,38px);line-height:1.1;letter-spacing:-.03em}
.ld{margin-top:12px;font-size:15px;line-height:1.55;color:var(--mist)}
form{margin-top:28px;display:flex;gap:10px}
input{flex:1;min-width:0;height:52px;padding:0 18px;border-radius:14px;border:1px solid var(--line);background:rgba(255,255,255,.06);color:var(--ink);font:500 16px Montserrat,system-ui,sans-serif;outline:none}
input:focus{border-color:var(--sky);box-shadow:0 0 0 3px rgba(127,208,240,.18)}
button{height:52px;padding:0 24px;border:0;border-radius:14px;background:var(--blue);color:#04203A;font:700 15px Montserrat,system-ui,sans-serif;cursor:pointer}
button:disabled{opacity:.6;cursor:default}
.st{margin-top:14px;min-height:22px;font-size:13.5px;color:var(--mist)}
.st.err{color:#F57BB5}
.bar{margin-top:8px;height:3px;border-radius:2px;background:rgba(255,255,255,.08);overflow:hidden}
.bar i{display:block;height:100%;width:0;background:linear-gradient(90deg,var(--blue),var(--pink));transition:width .2s}
.ft{margin-top:48px;padding-top:16px;border-top:1px solid var(--line);font-size:12px;color:rgba(246,248,251,.5)}
.ft a{color:inherit}
</style>
</head>
<body>
<main class="lk" id="lock">
  <img src="../../assets/logo_white.webp" alt="MCG">
  <p class="kk">Private client preview</p>
  <h1>__NAME__</h1>
  <p class="ld">Enter the password we shared with you to open it.</p>
  <form id="f" autocomplete="off"><input id="pw" type="password" placeholder="Password" aria-label="Password" autofocus required><button id="go">Open</button></form>
  <p class="st" id="st" role="status"></p>
  <div class="bar"><i id="pb"></i></div>
  <p class="ft">Prepared for you by MCG · <a href="https://thisismcg.com">thisismcg.com</a></p>
</main>
<script>
(function(){
  var SALT='__SALT__',IV='__IV__',ITER=__ITER__;
  var st=document.getElementById('st'),pb=document.getElementById('pb'),f=document.getElementById('f'),go=document.getElementById('go'),pw=document.getElementById('pw');
  function b64(s){var b=atob(s),u=new Uint8Array(b.length);for(var i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return u}
  function say(t,err){st.textContent=t;st.className='st'+(err?' err':'')}
  if(!window.crypto||!crypto.subtle||!window.DecompressionStream){say('This browser can\\u2019t open the preview. Please use an up-to-date Chrome, Safari or Edge.',1);go.disabled=true;return}
  var want=false,data=null;
  var dl=fetch('payload.bin').then(function(r){
    if(!r.ok)throw new Error('dl');
    var total=+r.headers.get('content-length')||0,rd=r.body.getReader(),parts=[],got=0;
    function pump(){return rd.read().then(function(x){if(x.done)return;parts.push(x.value);got+=x.value.length;if(total){pb.style.width=Math.min(100,got/total*100)+'%';if(want)say('Downloading\\u2026 '+Math.round(got/total*100)+'%')}return pump()})}
    return pump().then(function(){var u=new Uint8Array(got),o=0;parts.forEach(function(p){u.set(p,o);o+=p.length});pb.style.width='100%';return u.buffer})
  });
  dl.then(function(b){data=b},function(){say('The preview couldn\\u2019t be downloaded. Please check your connection and reload.',1)});
  f.addEventListener('submit',function(e){
    e.preventDefault();want=true;go.disabled=true;say(data?'Unlocking\\u2026':'Downloading\\u2026');
    var enc=new TextEncoder();
    crypto.subtle.importKey('raw',enc.encode(pw.value),'PBKDF2',false,['deriveKey']).then(function(base){
      return crypto.subtle.deriveKey({name:'PBKDF2',salt:b64(SALT),iterations:ITER,hash:'SHA-256'},base,{name:'AES-GCM',length:256},false,['decrypt'])
    }).then(function(key){return dl.then(function(buf){say('Unlocking\\u2026');return crypto.subtle.decrypt({name:'AES-GCM',iv:b64(IV)},key,buf)})})
    .then(function(plain){
      return new Response(new Blob([plain]).stream().pipeThrough(new DecompressionStream('gzip'))).text()
    },function(err){throw err&&err.message==='dl'?err:new Error('pw')})
    .then(function(txt){open(JSON.parse(txt))})
    .catch(function(err){go.disabled=false;want=false;if(err&&err.message==='pw'){say('That password didn\\u2019t work. Please try again.',1);pw.select()}else if(!(err&&err.message==='dl'))say('Something went wrong opening the preview. Please reload and try again.',1)});
  });
  function open(P){
    document.getElementById('lock-css').remove();
    if(P.title)document.title=P.title;
    document.body.innerHTML=P.head+P.body;
    var i=0;
    (function next(){
      if(i>=P.scripts.length)return;
      var s=document.createElement('script'),u=URL.createObjectURL(new Blob([P.scripts[i++]],{type:'text/javascript'}));
      s.src=u;s.onload=function(){URL.revokeObjectURL(u);next()};document.body.appendChild(s);
    })();
  }
})();
</script>
</body>
</html>
'''


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    src, out, name = sys.argv[1], sys.argv[2], sys.argv[3]
    password = os.environ.get('KZ_PASSWORD', '')
    if len(password) < 10:
        sys.exit('Set KZ_PASSWORD to a password of at least 10 characters.')
    built = build_payload(src)
    if os.environ.get('KZ_NO_BLOOM') == '1':
        built = drop_bloom(built)
    payload = json.dumps(built, ensure_ascii=False).encode('utf-8')
    salt, iv, ct = encrypt(gzip.compress(payload, 9), password)
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, 'payload.bin'), 'wb').write(ct)
    page = (LOCK_PAGE.replace('__NAME__', html.escape(name)).replace('__SALT__', base64.b64encode(salt).decode())
            .replace('__IV__', base64.b64encode(iv).decode()).replace('__ITER__', str(ITER)))
    open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(page)
    print(f'{out}: payload {len(ct) // 1024} KB (from {len(payload) // 1024} KB)')


if __name__ == '__main__':
    main()
