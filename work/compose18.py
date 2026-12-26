from compose14 import view
from sites18 import views
from pathlib import Path
import json
s=Path('page17.html').read_text('utf8')
s=s.replace('关于这座校园 · V17</h2><p>', '关于这座校园 · V18</h2><p>校门内两条草带对称补植，主要道路沿线重新排布行道树。可选“校门内树列”“入校林荫”“校门回望”近看，也可以从校门开始漫游。树种、树高、株距与数量为参考照片的估算。</p><p>')
def insert(arr,values):
 global s
 p=s.index('];',s.index('const '+arr+'='))
 s=s[:p]+','+json.dumps(values,ensure_ascii=False)[1:-1]+s[p:]
insert('views',[view(name,360,773,0,0,eye,look) for name,eye,look,_ in views])
insert('refs',[v[-1] for v in views])
s=s.replace('[0,1,35,27,31','[0,1,75,76,77,78,79,80,81,82,35,27,31')
s=s.replace('i===36||','i===76||i===77||i===36||')
Path('page18.html').write_text(s,'utf8')
exec(Path('walk18.py').read_text('utf8'))

