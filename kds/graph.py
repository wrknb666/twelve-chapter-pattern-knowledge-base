from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .core import ROOT, load_dataset, split_ids


def make_graph(root: Path = ROOT) -> dict[str, Any]:
    data = load_dataset(root)
    claim_by_relation = {row["relation_id"]: row for row in data["claims"]}
    source_by_id = {row["source_id"]: row for row in data["sources"]}

    nodes = []
    for row in data["entities"]:
        source_records = [source_by_id[sid] for sid in split_ids(row.get("source_ids")) if sid in source_by_id]
        nodes.append({
            "id": row["entity_id"],
            "label": row["name"],
            "type": row["entity_type"],
            "category": row.get("category", ""),
            "period": row.get("period", ""),
            "description": row.get("description", ""),
            "visual_form": row.get("visual_form", ""),
            "symbolic_meaning": row.get("symbolic_meaning", ""),
            "source_ids": split_ids(row.get("source_ids")),
            "source_titles": [source["title"] for source in source_records],
            "evidence_status": row.get("evidence_status", ""),
            "notes": row.get("notes", ""),
        })

    edges = []
    for row in data["relations"]:
        claim = claim_by_relation.get(row["relation_id"], {})
        edges.append({
            "id": row["relation_id"],
            "source": row["source_entity_id"],
            "target": row["target_entity_id"],
            "label": row["relation_type"],
            "statement": row["statement"],
            "claim_type": row.get("claim_type", ""),
            "confidence_label": row.get("confidence", ""),
            "source_ids": split_ids(row.get("evidence_source_ids")),
            "review_status": claim.get("review_status", "not_registered"),
            "notes": row.get("notes", ""),
        })

    return {
        "title": "中国古代冕服十二章纹知识图谱",
        "generated_by": "KDS 0.1.0",
        "notice": "边的存在表示知识库登记了该关系，不等于关系已完成逐条证据核验。",
        "counts": {"nodes": len(nodes), "edges": len(edges)},
        "nodes": nodes,
        "edges": edges,
    }


def render_html(graph: dict[str, Any]) -> str:
    payload = json.dumps(graph, ensure_ascii=False).replace("</", "<\\/")
    template = r'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>十二章纹知识蒸馏系统｜知识图谱</title>
<style>
:root{color-scheme:dark;--bg:#101722;--panel:#172231;--line:#2a3a4e;--text:#e8eef6;--muted:#9eafc2;--accent:#65c8bd}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:14px/1.55 system-ui,"Microsoft YaHei",sans-serif}
header{padding:18px 22px;border-bottom:1px solid var(--line);display:flex;gap:16px;align-items:center;justify-content:space-between;flex-wrap:wrap}
h1{font-size:19px;margin:0 0 4px}small,.muted{color:var(--muted)}
.controls{display:flex;gap:8px;flex-wrap:wrap}input,select,button{background:#202e40;color:var(--text);border:1px solid #40546d;border-radius:7px;padding:9px 11px}
input{min-width:220px}button{cursor:pointer}button:hover{border-color:var(--accent)}
main{display:grid;grid-template-columns:minmax(0,1fr) 320px;min-height:calc(100vh - 84px)}
#stage{position:relative;min-height:650px}canvas{width:100%;height:calc(100vh - 84px);min-height:650px;display:block}
aside{border-left:1px solid var(--line);background:var(--panel);padding:18px;overflow:auto}
.stat{display:inline-block;padding:5px 9px;border:1px solid var(--line);border-radius:20px;margin-right:6px;color:var(--muted)}
#detail h2{font-size:18px;margin:4px 0 8px}#detail h3{font-size:12px;color:var(--muted);text-transform:uppercase;margin:18px 0 5px}
#detail p{margin:5px 0;overflow-wrap:anywhere}.tag{display:inline-block;padding:3px 7px;border-radius:5px;background:#26394b;margin:2px 3px 2px 0;font-size:12px}
.legend{display:flex;gap:10px;flex-wrap:wrap;margin-top:10px}.dot{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:5px}
.note{padding:10px;border:1px solid var(--line);border-radius:8px;color:var(--muted);font-size:12px;margin-top:14px}
@media(max-width:850px){main{grid-template-columns:1fr}aside{border-left:0;border-top:1px solid var(--line)}canvas{height:65vh;min-height:480px}}
</style>
</head>
<body>
<header><div><h1>中国古代冕服十二章纹｜知识蒸馏系统</h1><small id="summary"></small><div class="legend" id="legend"></div></div>
<div class="controls"><input id="search" placeholder="搜索纹样、概念或文献…"><select id="type"><option value="">全部实体类型</option></select><button id="reset">重置视图</button></div></header>
<main><section id="stage"><canvas id="graph"></canvas></section><aside><div><span class="stat">节点 <b id="nodeCount"></b></span><span class="stat">关系 <b id="edgeCount"></b></span></div><div id="detail"><h2>选择一个知识节点</h2><p class="muted">点击图中的节点，查看知识说明、来源和关联关系。输入关键词可定位相关实体。</p></div><div class="note">证据提示：当前知识库关系边继承自已有关系数据，初始审核状态为“待人工复核”。边的存在不代表历史事实已被独立证实。请结合仓库中的 evidence.csv 和人工审核记录使用。</div></aside></main>
<script>
const DATA = __GRAPH_DATA__;
const canvas=document.getElementById('graph'),ctx=canvas.getContext('2d');
const search=document.getElementById('search'),typeSelect=document.getElementById('type'),detail=document.getElementById('detail');
const palette={'核心纹样':'#e9b86d','分类':'#65c8bd','象征概念':'#a78bfa','历史阶段':'#79a9e8','历史阶段子节点':'#79a9e8','服饰实体':'#e78c9b','视觉/设计概念':'#9bc77c','研究问题':'#f0a35e','文献/图像来源':'#9aa9ba'};
const types=[...new Set(DATA.nodes.map(n=>n.type))];
types.forEach(t=>{const o=document.createElement('option');o.value=t;o.textContent=t;typeSelect.appendChild(o)});
document.getElementById('summary').textContent='可追溯知识网络｜'+DATA.counts.nodes+' 个知识实体｜'+DATA.counts.edges+' 条登记关系';
document.getElementById('nodeCount').textContent=DATA.counts.nodes;document.getElementById('edgeCount').textContent=DATA.counts.edges;
document.getElementById('legend').innerHTML=types.map(t=>'<span><i class="dot" style="background:'+palette[t]+'"></i>'+t+'</span>').join('');
let nodes=[],nodeMap=new Map(),selected=null,hovered=null,scale=1,offsetX=0,offsetY=0;
function layout(){
 const w=canvas.clientWidth,h=canvas.clientHeight,min=Math.min(w,h);
 const grouped={};DATA.nodes.forEach(n=>(grouped[n.type]??=[]).push(n));
 const radii={'核心纹样':.23,'分类':.42,'象征概念':.52,'历史阶段':.58,'历史阶段子节点':.65,'服饰实体':.68,'视觉/设计概念':.73,'研究问题':.82,'文献/图像来源':.91};
 const typeIndex={};nodes=DATA.nodes.map(n=>({...n}));
 nodes.forEach(n=>{const list=grouped[n.type],i=list.findIndex(x=>x.id===n.id),angle=(2*Math.PI*i/Math.max(1,list.length))+(types.indexOf(n.type)*.31);const radius=(radii[n.type]||.7)*min*.47;n.x=w/2+Math.cos(angle)*radius;n.y=h/2+Math.sin(angle)*radius;});
 nodeMap=new Map(nodes.map(n=>[n.id,n]));
}
function active(n){const q=search.value.trim().toLowerCase(),t=typeSelect.value;return(!t||n.type===t)&&(!q||(n.label+' '+n.id+' '+n.description+' '+n.symbolic_meaning).toLowerCase().includes(q))}
function draw(){
 const dpr=window.devicePixelRatio||1,w=canvas.clientWidth,h=canvas.clientHeight;
 canvas.width=Math.floor(w*dpr);canvas.height=Math.floor(h*dpr);ctx.setTransform(dpr,0,0,dpr,0,0);ctx.clearRect(0,0,w,h);
 ctx.save();ctx.translate(w/2+offsetX,h/2+offsetY);ctx.scale(scale,scale);ctx.translate(-w/2,-h/2);
 const q=search.value.trim(),t=typeSelect.value;
 DATA.edges.forEach(e=>{const a=nodeMap.get(e.source),b=nodeMap.get(e.target);if(!a||!b)return;const hit=(selected&&(e.source===selected.id||e.target===selected.id))||(!selected&&q&&(active(a)||active(b)));ctx.beginPath();ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y);ctx.strokeStyle=hit?'rgba(101,200,189,.85)':'rgba(130,153,178,.16)';ctx.lineWidth=hit?1.8:.7;ctx.stroke()});
 nodes.forEach(n=>{const match=active(n),linked=selected&&DATA.edges.some(e=>(e.source===selected.id&&e.target===n.id)||(e.target===selected.id&&e.source===n.id));const focus=match&&(q||t)||n===selected||n===hovered||linked;ctx.beginPath();ctx.arc(n.x,n.y,n.type==='核心纹样'?7: n.type==='分类'?6:4,0,Math.PI*2);ctx.fillStyle=palette[n.type]||'#9aa9ba';ctx.globalAlpha=focus||(!q&&!t)?1:.18;ctx.fill();ctx.globalAlpha=1;if(n.type==='核心纹样'||n===selected||n===hovered){ctx.font=n===selected?'bold 13px sans-serif':'11px sans-serif';ctx.fillStyle='#edf3fa';ctx.fillText(n.label,n.x+9,n.y-8)}});
 ctx.restore();
}
function showNode(n){
 selected=n;const edges=DATA.edges.filter(e=>e.source===n.id||e.target===n.id);
 detail.innerHTML='<h2>'+esc(n.label)+' <small>('+esc(n.id)+')</small></h2><span class="tag">'+esc(n.type)+'</span>'+(n.category?'<span class="tag">'+esc(n.category)+'</span>':'')+
 '<h3>知识说明</h3><p>'+esc(n.description||'暂无描述')+'</p>'+
 (n.visual_form?'<h3>视觉形态</h3><p>'+esc(n.visual_form)+'</p>':'')+
 (n.symbolic_meaning?'<h3>象征解释</h3><p>'+esc(n.symbolic_meaning)+'</p>':'')+
 '<h3>来源编号</h3><p>'+((n.source_ids||[]).map(esc).join('、')||'未登记')+'</p>'+
 '<h3>关联关系（'+edges.length+'）</h3>'+edges.slice(0,18).map(e=>'<p>'+esc(e.source===n.id?'→ ':'← ')+esc(e.label)+'：'+esc(e.statement)+' <small>['+esc(e.review_status)+']</small></p>').join('')+
 (n.notes?'<h3>备注</h3><p>'+esc(n.notes)+'</p>':'');
 draw();
}
function esc(s){return String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
function resize(){layout();draw()}window.addEventListener('resize',resize);
canvas.addEventListener('mousemove',ev=>{const r=canvas.getBoundingClientRect(),x=(ev.clientX-r.left-wCenter())/scale+canvas.clientWidth/2,y=(ev.clientY-r.top-hCenter())/scale+canvas.clientHeight/2;hovered=nodes.find(n=>Math.hypot(n.x-x,n.y-y)<10)||null;canvas.style.cursor=hovered?'pointer':'default';draw()});
function wCenter(){return canvas.clientWidth/2+offsetX}function hCenter(){return canvas.clientHeight/2+offsetY}
canvas.addEventListener('click',ev=>{const r=canvas.getBoundingClientRect(),x=(ev.clientX-r.left-wCenter())/scale+canvas.clientWidth/2,y=(ev.clientY-r.top-hCenter())/scale+canvas.clientHeight/2;const n=nodes.find(v=>Math.hypot(v.x-x,v.y-y)<12);if(n)showNode(n)});
canvas.addEventListener('wheel',ev=>{ev.preventDefault();scale=Math.max(.55,Math.min(2.4,scale*(ev.deltaY<0?1.08:.92)));draw()},{passive:false});
search.addEventListener('input',()=>{const q=search.value.trim().toLowerCase();const n=nodes.find(v=>q&&(v.label+' '+v.id).toLowerCase().includes(q));if(n)showNode(n);else draw()});
typeSelect.addEventListener('change',draw);document.getElementById('reset').addEventListener('click',()=>{search.value='';typeSelect.value='';selected=null;scale=1;offsetX=0;offsetY=0;detail.innerHTML='<h2>选择一个知识节点</h2><p class="muted">点击图中的节点，查看知识说明、来源和关联关系。</p>';draw()});
resize();
</script></body></html>'''
    return template.replace("__GRAPH_DATA__", payload)


def build_graph(root: Path = ROOT, output_dir: Path | None = None) -> dict[str, Any]:
    graph = make_graph(root)
    destination = output_dir or (root / "graphs")
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "graph.json").write_text(
        json.dumps(graph, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (destination / "graph.html").write_text(render_html(graph), encoding="utf-8")
    return graph
