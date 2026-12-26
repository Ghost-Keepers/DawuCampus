from pathlib import Path
import base64,json
def src(p):
 return "data:image/jpeg;base64,"+base64.b64encode(p.read_bytes()).decode()
def prior(key):
 return Path('before12_'+key+'.jpg') if key in ('TeachingFront','StairsDetail','LabSide','LabSideDetail','OfficeDetail') else Path('v11',key+'.jpg')
items=[]
for key,name,tip in [
 ('TeachingFront','教学楼','看三段退台屋面、圆洞、外廊和立柱上的红色竖幅。'),
 ('StairsDetail','外楼梯','看半圆平台外的细钢丝、连续扶手和踏步边缘。'),
 ('TeachingDetail','教室外廊','比较走廊栏杆、高窗、门边告示与檐口。'),
 ('LabSide','实验楼','从球场一侧看山墙分格、挑檐、窗带和圆弧转角。'),
 ('LabSideDetail','屋顶水箱','看冲压钢板的拼缝、圆形凸面和支座。'),
 ('LabDetail','实验楼入口','看窗下护栏、雨棚收边和立柱底座。'),
 ('Office','行政楼','看入口石框、弧形窗带和圆形大厅的金属压边。'),
 ('OfficeDetail','行政楼门厅','比较门厅石材分缝、双扇门把手、墙灯和台阶扶手。')]:
 items.append([name,tip,src(prior(key)),src(Path('..',key+'.jpg'))])
page="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>大悟一中 · 建筑细节对比</title><style>
*{box-sizing:border-box}body{margin:0;background:#f5f5ef;color:#203f3a;font:15px/1.6 'Microsoft YaHei',sans-serif}
main{width:min(94vw,1440px,calc((100vh - 188px)*1.74));min-width:min(94vw,660px);margin:3vh auto}
header,footer{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}
h1{margin:0;font:600 clamp(20px,2.1vw,30px) SimSun,serif;letter-spacing:.06em}nav{display:flex;flex-wrap:wrap;gap:3px}
button{font:inherit;font-size:14px;cursor:pointer;border:none;border-radius:20px;padding:8px 12px;color:inherit;background:transparent}
button:hover{background:#e1eae2}button[aria-pressed=true]{background:#21594d;color:white}
section{margin:19px 0 14px;position:relative;aspect-ratio:2000/1150;border-radius:14px;overflow:hidden;box-shadow:0 3px 18px #193c291a;--p:50%}
img,input{position:absolute;inset:0;width:100%;height:100%;margin:0}#old{clip-path:inset(0 calc(100% - var(--p)) 0 0)}
i{position:absolute;background:white;top:0;height:100%;width:2px;left:var(--p);box-shadow:0 0 6px #0006}
i:after{content:'‹　›';font:700 21px/42px Arial;text-align:center;color:#194d42;position:absolute;top:50%;left:1px;transform:translate(-50%,-50%);width:42px;height:42px;background:white;border-radius:50%;box-shadow:0 4px 18px #0003}
b{font-size:13px;position:absolute;top:15px;left:15px;padding:5px 13px;color:white;background:#1f3634cf;border-radius:7px}b+b{left:auto;right:15px}
input{opacity:0;cursor:ew-resize;touch-action:none}section:focus-within{outline:2px solid #548a80}small{color:#57726c}
@media(max-width:650px){button{font-size:13px;padding:6px 9px}main{margin-top:16px}section{margin-top:12px}footer{font-size:13px}}
</style><main><header><h1>大悟一中 · 建筑细节对比</h1><nav></nav></header>
<section><img id="now" alt="新版模型"><img id="old" alt="上一版模型"><i></i><b>第 11 版</b><b>第 12 版</b><input aria-label="新旧模型分界位置" type="range" value="50"></section>
<footer><span></span><small>左右拖动分隔线，比较相同机位</small></footer></main>
<script>const items=ITEMS,$=s=>document.querySelector(s);
items.forEach(([title,tip,a,b],idx)=>{const e=document.createElement('button');e.textContent=title;$('nav').append(e);
e.onclick=()=>{document.querySelectorAll('button').forEach(q=>q.setAttribute('aria-pressed',q===e));$('#now').src=b;$('#old').src=a;$('span').textContent=tip};
if(!idx)e.click()});
$('input').oninput=e=>$('section').style.setProperty('--p',e.target.value+'%');</script></html>"""
Path('../新旧效果对比.html').write_text(page.replace("ITEMS",json.dumps(items,ensure_ascii=False)),'utf8')

