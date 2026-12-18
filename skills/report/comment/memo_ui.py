"""Comment layer for a single-file HTML report (report/comment sub-skill, 2026-12-13).

Every paragraph, bullet, caption, figure, table and heading gets a pencil button on hover. A memo opens as a box under
the item and is saved while typing (browser localStorage). The bottom-right bar has four buttons:
  - 메모 포함 HTML 저장: downloads a copy of the page with the memos inside it (<script id="mm-preset">).
                         Opening that copy shows the memos on any computer; Claude can read them from the file.
  - JSON 저장: downloads <report>_memos.json (item text, section, memo).
  - 복사: copies the memos as text for pasting into a chat.
  - 모두 지우기.

Use in build_report.py, just before the HTML is written:
    import memo_ui
    html = memo_ui.inject(html)                 # storage key from the page title
    html = memo_ui.inject(html, key="proj_v2")  # fixed key; bump it to clear memos after they were applied
"""
import json

CSS = """
<style>
.mm-t{position:relative}
.mm-b{position:absolute;right:-34px;top:0;width:26px;height:22px;border:0;border-radius:4px;background:#e9edf2;color:#33415c;font-size:14px;line-height:22px;cursor:pointer;opacity:0;padding:0}
.mm-t:hover>.mm-b,.mm-b.on{opacity:1}
.mm-b.on{background:#f6c453;color:#222}
.mm-x{display:block;width:100%;box-sizing:border-box;margin:6px 0 12px;padding:9px 12px;border:0;border-radius:8px;background:#fff3c4;color:#222;font:inherit;font-size:14.5px;min-height:54px;resize:vertical;outline:none}
.mm-x:focus{background:#ffecb0}
#mm-bar{position:fixed;right:14px;bottom:14px;z-index:99;background:#22304a;color:#fff;border-radius:8px;padding:8px 10px;font-size:14px;display:flex;gap:8px;align-items:center;flex-wrap:wrap}
#mm-bar button{border:0;border-radius:5px;background:#f6c453;color:#222;font-size:14px;padding:4px 9px;cursor:pointer}
#mm-bar button.g{background:#55627a;color:#fff}
@media print{.mm-b,#mm-bar{display:none}}
</style>"""

JS = r"""
<script>
(function(){
  var KEY=__KEY__, M={};
  try{M=JSON.parse(localStorage.getItem(KEY)||'{}')}catch(e){M={}}
  var pre=document.getElementById('mm-preset');
  if(pre){try{var P=JSON.parse(pre.textContent);for(var k in P){if(!M[k])M[k]=P[k]}}catch(e){}}
  function keep(){try{localStorage.setItem(KEY,JSON.stringify(M))}catch(e){} count()}
  function hash(s){var h=5381;for(var i=0;i<s.length;i++){h=((h<<5)+h+s.charCodeAt(i))|0}return (h>>>0).toString(36)}
  function idtext(el){  // stable across language switch and open/closed toggles: textContent, first 70 characters
    var t=(el.textContent||'').replace(/✎/g,'').replace(/\s+/g,' ').trim();
    if(!t){var img=el.querySelector&&el.querySelector('img,video');t=img?(img.getAttribute('alt')||''):''}
    if(!t){var c=el.nextElementSibling;t=((c&&c.textContent)||'').replace(/\s+/g,' ').trim().slice(0,40)}
    return t.slice(0,70)}
  function label(el){  // what the reader sees (hidden language removed), used only for the saved text
    var t=(el.innerText||el.textContent||'').replace(/✎/g,'').replace(/\s+/g,' ').trim();
    var img=el.querySelector&&el.querySelector('img,video');
    if(!t&&img){t='[figure] '+(img.getAttribute('alt')||'')}
    if(!t&&el.querySelector&&el.querySelector('svg')){var c=el.nextElementSibling;t='[figure] '+((c&&c.textContent)||'').replace(/\s+/g,' ').trim().slice(0,40)}
    return t.slice(0,70)}
  function section(el){var p=el,h='';while(p&&!h){var q=p.previousElementSibling;while(q&&!h){if(/^H[123]$/.test(q.tagName)){h=(q.innerText||q.textContent).replace(/✎/g,'').replace(/\s+/g,' ').trim().slice(0,40)}q=q.previousElementSibling}p=p.parentElement}return h}
  function openBox(el,id,btn){
    var nx=el.nextElementSibling; if(nx&&nx.classList.contains('mm-x')){return nx}
    var ta=document.createElement('textarea');ta.className='mm-x';ta.placeholder='메모 (자동 저장)';ta.value=(M[id]&&M[id].memo)||'';
    ta.addEventListener('input',function(){var v=ta.value.trim();if(v){M[id]={at:label(el),sec:section(el),memo:v}}else{delete M[id]}btn.classList.toggle('on',!!v);keep()});
    el.parentNode.insertBefore(ta,el.nextSibling);return ta}
  var seen={};
  document.querySelectorAll('body p, body li, body h1, body h2, body h3, body div.fig, body table').forEach(function(el){
    if(el.closest('#mm-bar')||el.closest('header')||el.closest('footer')||(el.tagName==='P'&&el.closest('li'))||(el.tagName==='TABLE'&&el.closest('div.fig')))return;
    var base=el.tagName+hash(idtext(el)), id=base, n=1; while(seen[id]){id=base+'_'+(++n)} seen[id]=1;
    el.classList.add('mm-t');
    var b=document.createElement('button');b.className='mm-b';b.type='button';b.textContent='✎';b.title='메모';
    b.addEventListener('click',function(ev){ev.stopPropagation();ev.preventDefault();openBox(el,id,b).focus()});
    el.appendChild(b);
    if(M[id]){b.classList.add('on');openBox(el,id,b)}
  });
  var bar=document.createElement('div');bar.id='mm-bar';
  bar.innerHTML='<span id="mm-n"></span><button id="mm-html" type="button">메모 포함 HTML 저장</button><button id="mm-json" type="button" class="g">JSON 저장</button><button id="mm-copy" type="button" class="g">복사</button><button id="mm-clear" class="g" type="button">모두 지우기</button>';
  document.body.appendChild(bar);
  function rows(){return Object.keys(M).map(function(k){return M[k]})}
  function text(){return rows().map(function(r,i){return (i+1)+'. ['+r.sec+'] "'+r.at+'"\n   -> '+r.memo}).join('\n\n')}
  function count(){document.getElementById('mm-n').textContent='메모 '+rows().length+'개'}
  function stem(){var p=decodeURIComponent(location.pathname.split('/').pop()||'report.html');return p.replace(/(_memo)?\.html?$/i,'')}
  function dl(name,blob){var a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=name;document.body.appendChild(a);a.click();a.remove()}
  document.getElementById('mm-json').addEventListener('click',function(){dl(stem()+'_memos.json',new Blob([JSON.stringify(rows(),null,1)],{type:'application/json'}))});
  document.getElementById('mm-html').addEventListener('click',function(){
    var c=document.documentElement.cloneNode(true);
    c.querySelectorAll('.mm-b,.mm-x,#mm-bar,#mm-preset').forEach(function(e){e.remove()});
    c.querySelectorAll('.mm-t').forEach(function(e){e.classList.remove('mm-t')});
    var s=document.createElement('script');s.id='mm-preset';s.type='application/json';s.textContent=JSON.stringify(M).replace(/</g,'\\u003c');
    c.querySelector('head').appendChild(s);
    dl(stem()+'_memo.html',new Blob(['<!DOCTYPE html>\n'+c.outerHTML],{type:'text/html'}))});
  document.getElementById('mm-copy').addEventListener('click',function(){var t=text(),me=this;
    if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(t)}else{var x=document.createElement('textarea');x.value=t;document.body.appendChild(x);x.select();document.execCommand('copy');x.remove()}
    me.textContent='복사됨';setTimeout(function(){me.textContent='복사'},1200)});
  document.getElementById('mm-clear').addEventListener('click',function(){if(!confirm('메모를 모두 지울까요?'))return;M={};keep();document.querySelectorAll('.mm-x').forEach(function(x){x.remove()});document.querySelectorAll('.mm-b.on').forEach(function(x){x.classList.remove('on')})});
  count();
})();
</script>"""


def inject(html, key=None):
    """Add the comment layer before </body>. key=None uses the page title, so two reports do not share memos."""
    assert html.count("</body>") == 1, "need exactly one </body>"
    k = json.dumps(key) if key else "'report_memos::'+(document.title||location.pathname)"
    return html.replace("</body>", CSS + JS.replace("__KEY__", k) + "</body>")


def read(path):
    """Memos from a downloaded *_memo.html (the mm-preset block) or a *_memos.json, as a list of {at, sec, memo}."""
    s = open(path, encoding="utf-8").read()
    if path.endswith(".json"):
        return json.loads(s)
    i = s.find('id="mm-preset"')
    if i < 0:
        return []
    a = s.index(">", i) + 1
    b = s.index("</script>", a)
    return list(json.loads(s[a:b]).values())


if __name__ == "__main__":
    import sys
    for n, r in enumerate(read(sys.argv[1]), 1):
        print(f"{n}. [{r.get('sec', '')}] {r.get('at', '')}\n   -> {r['memo']}\n")
