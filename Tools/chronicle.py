"""Usage: python Tools/chronicle.py <awakening-report.txt> <destination.html>"""
import json
import sys
from pathlib import Path


def render(raw):
    weeks = {}
    for block in raw.split("# ")[1:]:
        title, *lines = block.strip().splitlines()
        rows = [line.split("|", 2) for line in lines]
        if sum(k == "行动" for k, day, text in rows) != 49:
            raise ValueError(title)
        weeks[title] = rows
    if not weeks:
        raise ValueError("Missing awakening-report")
    return PAGE.replace("@WEEKS@", json.dumps(weeks, ensure_ascii=False).replace("<", r"\u003c"))


PAGE = r"""<!doctype html><html lang=zh-CN><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>在我忘记以前 · 未至之日</title>
<style>
*{box-sizing:border-box}body{margin:auto;max-width:1100px;background:#f2efe6;color:#263b43;font:16px/1.7 system-ui,"Microsoft YaHei",sans-serif}
header{background:#162f3e;color:#fff8e9;padding:5%;border-bottom:5px solid #d59b55}main{padding:1% 5% 5%}h1{font:600 clamp(34px,6vw,68px) serif;letter-spacing:.08em;margin:22px 0}
small{color:#eab778;letter-spacing:.14em}p{max-width:840px}h2{font-size:23px;margin:30px 0 10px}button,select{font:inherit;cursor:pointer;padding:6px 10px;border:1px solid #b8c7c6;border-radius:5px;background:#fffdf5;color:#25414d;margin:3px}
button:hover,button:focus,.sel{background:#193e4e;color:white}button{font-size:14px}.scroll{overflow:auto}table{border-collapse:collapse;min-width:100%;text-align:center;white-space:nowrap}
td,th{border-bottom:1px solid #d7d8ce;padding:4px;font-size:14px}td button{width:90%;margin:0;border:none}th{color:#53686d}.yes{background:#205c60;color:white}.wait{background:#f3d4a4;color:#5a3516}.idle{color:#9da9a6}
#bar{position:sticky;top:0;padding:6px 0;background:#f2efe6}section,details{background:#fffdf5;border-radius:8px;padding:14px 18px;margin:12px 0}
article{display:flex;gap:12px;padding:9px 0;border-top:1px solid #e6e6db;font-size:15px}b{min-width:66px;color:#97511a}summary{cursor:pointer;font-weight:600}
#numbers{display:flex;gap:3%;flex-wrap:wrap}#numbers div{padding:5px}strong{font-size:28px;display:block;color:#9fe2cf}#pair{max-height:360px;overflow:auto}
</style>
<header><small>未至之日　/　南洄市　·　觉醒观察手记</small><h1>在我忘记以前</h1>
<p>记住一个人，不代表对方也记得你。每轮醒来，所有人都要重新面对自己的执念。只要本轮觉醒，就能带走这一轮的经历。</p><div id=numbers></div></header>
<main><h2>谁带走了这七天</h2><p>点击格子跳到觉醒当天。深绿表示觉醒并用过能力，浅金表示觉醒后没有使用。两种都能留存。横线表示当轮没有觉醒。</p><div id=grid class=scroll></div>
<h2>两人之间发生了什么</h2><select id=person></select><select id=other></select>
<p>按当事人姓名查找相认、试探、失约、坦白、觉醒与回忆。点日期可回到当天。</p><section id=pair></section>
<h2 id=title>逐日追溯</h2><div id=bar><select id=round></select><select id=day></select><select id=who></select></div><div id=feed></div>
<p>「触动」中的数字用于复核共鸣、情感与选择代价，包含不同主题积累的加分。它们不向游戏角色显示。这里的「达成」沿用旧日志名，代表首次使用成功。观察视角能看到各方内心，人物只能接触自己的经历。</p>
<p>七人排班逻辑模拟。进度指个人事务，不裁定白塔结局。每轮结束后，下一轮会清空能力、承诺与当轮许可。</p></main>
<script>
const data=@WEEKS@;
const weeks=Object.values(data),titles=Object.keys(data),$=id=>document.getElementById(id);
const names=weeks[0].filter(r=>r[0]==='目标').map(r=>r[2].split(' · ')[0]);
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const opts=(id,list)=>$(id).innerHTML=list.map(v=>'<option>'+esc(v)+'</option>').join('');
opts('round',titles);opts('day',Array.from({length:7},(_,i)=>'第 '+(i+1)+' 天'));opts('who',['全部人物',...names]);
opts('person',names);opts('other',names);$('person').value='唐见微';$('other').value='许观山';
const count=k=>weeks.reduce((n,w)=>n+w.filter(r=>r[0]===k).length,0);
$('numbers').innerHTML=[[weeks.length,'轮回'],[count('行动'),'个人行动'],[count('觉醒'),'觉醒'],[count('觉醒')-count('达成'),'觉醒后未使用'],[count('唤回'),'唤回旧事']].map(([v,t])=>'<div><strong>'+v+'</strong>'+t+'</div>').join('');
const button=(i,d,t,c='')=>'<button class="'+c+'" onclick="jump('+i+','+d+')">'+esc(t)+'</button>';
$('grid').innerHTML='<table><tr><th>轮次</th>'+names.map(n=>'<th>'+esc(n)+'</th>').join('')+'</tr>'+weeks.map((w,i)=>'<tr><td>'+button(i,1,titles[i])+'</td>'+names.map(n=>{
 const find=k=>w.find(([t,d,s])=>t===k&&s.startsWith(n+' · ')),a=find('觉醒'),u=find('达成');
 return '<td>'+button(i,a?a[1]:1,a?'第 '+a[1]+' 天':'—',a?(u?'yes':'wait'):'idle')+'</td>'
}).join('')+'</tr>').join('')+'</table>';
function pair(){
 let a=$('person').value,b=$('other').value,keys='试探 相认 陌生 守约 背约 转折 觉醒 唤回 改口 掩饰 追问 坦白 圆谎 谢绝 阻止 促成'.split(' ');
 $('pair').innerHTML=a===b?'请选择不同人物':weeks.map((w,i)=>w.filter(([k,d,v])=>keys.includes(k)&&v.includes(a)&&v.includes(b)).map(([k,d,v])=>'<article>'+button(i,d,(i+1)+'轮 / '+d+'日')+'<b>'+esc(k)+'</b><span>'+esc(v)+'</span></article>').join('')).join('')||'没有共同记录';
}
function jump(i,d){$('round').selectedIndex=i;$('day').selectedIndex=d-1;$('who').selectedIndex=0;render();$('title').scrollIntoView()}
function render(){
 let f=$('who'),w=weeks[$('round').selectedIndex],day=$('day').selectedIndex+1;
 let rows=w.filter(([k,d,s])=>+d===day&&(!f.selectedIndex||s.includes(f.value)));
 $('feed').innerHTML=['觉醒 达成 转折 唤回 旧事 试探 陌生 相认 放弃觉醒 释怀 掩饰 改口 坦白 背约 轮末','触动','行动 进度','促成 阻止 干预 避险 环境 公示','醒来 牵挂 心绪 镜像 印象 揣摩','邀约 结盟 权衡 拒绝',''].map((g,i)=>{
 let part=rows.filter(([k])=>!g||g.split(' ').includes(k));rows=rows.filter(r=>!part.includes(r));
 return part.length?'<details '+(i<3?'open':'')+'><summary>'+['关键事件','为什么会触动他','七人行动和结果','环境与介入','记忆和判断','谈判','其他记录'][i]+'　'+part.length+'</summary>'+part.map(([k,d,s])=>'<article><b>'+esc(k)+'</b><span>'+esc(s)+'</span></article>').join('')+'</details>':'';
 }).join('')||'当日没有匹配记录';
}
$('person').onchange=$('other').onchange=pair;$('round').onchange=$('day').onchange=$('who').onchange=render;
$('day').selectedIndex=5;pair();render();
</script></html>"""


if __name__ == "__main__":
    Path(sys.argv[2]).write_text(render(Path(sys.argv[1]).read_text("utf-8-sig")), encoding="utf-8")
