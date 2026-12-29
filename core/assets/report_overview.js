/* A single layout for the entire embedded inventory. Use object identity, never a
   display name, to distinguish homonyms and domain buckets in different groups. */
function inventoryLayout(groups) {
  const root = {x:0, y:0, type:"root", total:0};
  const nodes = [root], index = new Map();
  const tau = Math.PI * 2;
  // Reserve space for empty entities. A dense fan needs less space per dot than a named branch.
  const weight = d => 1.5 + .8 * Math.pow(d.rows.length,.75);
  const branches = groups.map(g => ({g, size:Math.max(2, g.domains.reduce((n,d) => n + weight(d),0))}));
  function ring(items, start, arc, place) {
    if (!items.length) return;
    const total = items.reduce((sum,item) => sum + item.size,0);
    const floor = Math.min(.06,arc/items.length/3);
    const factor = (arc - floor*items.length) / total;
    for (const item of items) {
      const span = floor + factor * item.size;
      place(item,start + span/2,span);
      start += span;
    }
  }
  function put(parent,type,angle,r,span,data) {
    const p = {parent,type,angle,r,x:r*Math.cos(angle),y:r*Math.sin(angle),spacing:r*Math.min(1,span),...data};
    nodes.push(p);
    return p;
  }
  // Spread large branches around the hub and keep small ones between them.
  branches.sort((a,b) => b.size - a.size);
  const lanes = [[],[]], load = [0,0];
  for (const branch of branches) {
    const lane = load[0] <= load[1] ? 0 : 1;
    lanes[lane].push(branch);
    load[lane] += branch.size;
  }
  function branch({g}, angle, arc) {
    root.total += g.total;
    const solo = branches.length === 1;
    const domains = g.domains.map(d => ({d,size:weight(d)}));
    const org = solo ? Object.assign(root,{type:"org",g}) :
      put(root,"org",angle,domains.length ? .35 : .88,arc,{g,total:g.total});
    index.set(g,org);
    // If only one group exists it is the hub. Do not add a duplicate report node.
    ring(domains,angle - arc/2,arc,({d},a,span) => {
      const n = d.rows.length;
      const radius = n ? (solo ? .45 : .66) : .92;
      const bucket = put(org,"domain",a,radius,span,{g,d,total:n});
      index.set(d,bucket);
      // Stagger deep fans in bands so hundreds of rows do not collapse into one solid arc.
      const fan = span * .93;
      const depth = n <= 10 ? 1 : Math.min(Math.ceil(n/4),Math.max(1,Math.round(Math.sqrt(n*.19/fan))));
      const step = .20/Math.max(1,depth-1);
      d.rows.forEach((id,i) => {
        const r = 1 - (i%depth)*step;
        put(bucket,"row",a + ((i+.5)/n - .5)*fan,r,Math.min(fan*depth/n,step/r),{g,d,id});
      });
    });
  }
  if (branches.length === 1) branch(branches[0],0,tau);
  else for (let i = 0; i < lanes.length; i++) {
    const lane = lanes[i];
    if (!lane.length) continue;
    // Centre the widest group on the long axis; split the remainder on both sides.
    const before = lane.filter((_,j) => j % 2 === 1).reverse();
    const after = lane.filter((_,j) => j % 2 === 0 && j > 0);
    const ordered = [...before, lane[0], ...after];
    ring(ordered,(i-.5)*Math.PI,Math.PI,branch);
  }
  return {nodes,index,root};
}

// Lines and marks are painted in one canvas. Only visible labels and controls
// use DOM elements, keeping the scene responsive even for dense record fans.
function createOverview({stage,groups,t,get,el,button,icon,title,groupHint,domainTitle,domainValue,
                         orgIcon,rowTitle,rowHint,count,open,showRows}) {
  const {nodes,index,root} = inventoryLayout(groups);
  const canvas = el("canvas","map-network");
  canvas.setAttribute("aria-hidden","true");
  const ctx = canvas.getContext("2d");
  const layer = el("div","map-captions");
  const tip = el("div","map-hover");
  tip.hidden = true;
  stage.append(canvas,layer,tip);
  const active = () => get("shell").classList.contains("expanded");
  let w,h,rx,ry,zoom=1,cx=0,cy=0,selected,reviewing,frame,limit=16;
  const controls = new Map();
  const clamp = (x,min,max) => Math.min(max,Math.max(min,x));
  const label = p => p === root && !p.g ? t("全局资产","All assets") :
    p.id ? rowTitle(p.id) : p.d ? domainTitle(p.d) : title(p.g);
  const hint = p => p.id ? rowHint(p.id) : p.d ? domainValue(p.d) : p.g ? groupHint(p.g) : count(p.total);
  const hit = p => selected ? p === selected || p.parent === selected || p.parent?.parent === selected :
    reviewing && p.g && !p.g.name;
  const point = e => {
    const box = stage.getBoundingClientRect();
    return {x:e.clientX-box.left,y:e.clientY-box.top};
  };
  function activate(p) {
    if (p.id) showRows("#" + p.id + " · " + rowTitle(p.id),[p.id]);
    else if (p.g) open(p.g,p.d || null);
    else open();
  }
  function mark(p) {
    const item = button("map-pin","",() => activate(p));
    const name = label(p), note = hint(p);
    if (!p.captionWidth) {
      ctx.font = "650 13px system-ui, sans-serif";
      const nameWidth = ctx.measureText(name).width;
      ctx.font = "12px system-ui, sans-serif";
      const textWidth = Math.max(nameWidth,ctx.measureText(note).width);
      p.captionWidth = p === root ? 172 : clamp(Math.ceil(textWidth)+16,76,p.id ? 152 : 164);
    }
    item.classList.add("pin-" + (p === root ? "hub" : p.type));
    item.title = name + " · " + note;
    item.setAttribute("aria-label",item.title);
    item.dataset.state = p.d?.state || p.g?.status.state || "";
    if (p.id) item.dataset.row = p.id;
    const glyph = el("span","map-mark");
    glyph.append(icon(p.id ? "row" : p.d ? "domain" : p.g ? orgIcon(p.g) : "all"));
    const caption = el("span","map-caption");
    caption.append(el("strong","",name),el("small","",note));
    item.append(glyph,caption);
    controls.set(p,item);
    layer.append(item);
    return item;
  }
  function draw() {
    frame = null;
    if (!active() || !w || !h) return;
    ctx.clearRect(0,0,w,h);
    // Preserve ellipse proportions while zooming, rotating the long axis on phones.
    const candidates = [];
    for (const p of nodes) {
      p.left = w/2 + (p.u-cx)*rx*zoom;
      p.top = h/2 + (p.v-cy)*ry*zoom;
      const space = p === root ? Infinity :
        Math.hypot(p.v * rx,p.u * ry) * Math.min(1,p.spacing / p.r) * zoom;
      p.visible = p.left >= 0 && p.left <= w && p.top >= 0 && p.top <= h;
      p.rad = p === root ? 25 : p.id ? clamp(space*.30,1,4) : clamp(space*.37,2,p.d ? 14 : 18);
      if (p.visible && (!p.id || space > 29)) candidates.push(p);
    }
    for (const p of nodes) {
      const q = p.parent;
      if (!q || (Math.max(p.left,q.left)<0 || Math.max(p.top,q.top)<0 ||
                 Math.min(p.left,q.left)>w || Math.min(p.top,q.top)>h)) continue;
      const bold = hit(p);
      ctx.strokeStyle = bold ? (p.id ? "#67999d" : "#23757c") : p.id ? "#83a5b3" : "#8daab8";
      ctx.globalAlpha = p.id ? clamp(4/Math.sqrt(q.total),.065,.66) : 1;
      ctx.lineWidth = p.id ? .8 : bold ? 1.8 : 1.15;
      ctx.setLineDash(p.type === "org" ? [4,5] : []);
      ctx.beginPath();
      ctx.moveTo(q.left,q.top);
      if (q === root || p.id) ctx.lineTo(p.left,p.top);
      else {
        const mid = (q.r+p.r)/2;
        ctx.bezierCurveTo(q.left + q.u*(mid/q.r-1)*rx*zoom, q.top + q.v*(mid/q.r-1)*ry*zoom,
                          p.left + p.u*(mid/p.r-1)*rx*zoom, p.top + p.v*(mid/p.r-1)*ry*zoom,p.left,p.top);
      }
      ctx.stroke();
    }
    ctx.globalAlpha = 1;
    ctx.setLineDash([]);
    for (const p of nodes) {
      if (!p.visible) continue;
      ctx.beginPath();
      ctx.arc(p.left,p.top,p.rad,0,2*Math.PI);
      ctx.fillStyle = p.id ? (hit(p) ? "#196f78" : "#53768a") : "#f8fbfc";
      ctx.fill();
      if (!p.id) {
        ctx.lineWidth = 1.5;
        if (!p.d && !p.total) ctx.setLineDash([3,2]);
        ctx.strokeStyle = hit(p) || !p.d ? "#17656c" : "#6b929d";
        ctx.stroke();
        ctx.setLineDash([]);
      }
    }
    // Keep labels upright at screen size. Reserve icons first so captions never cover another branch.
    const priority = p => p === selected ? 0 : p === root ? 1 : p.id ? 5 : hit(p) ? 2 : p.d ? 4 : 3;
    candidates.sort((a,b) => priority(a)-priority(b) || b.total-a.total);
    const keep = new Set(), boxes = [];
    const free = (x,y,a,b) => !boxes.some(([l,t,r,d]) => x < r && a > l && y < d && b > t);
    for (const p of candidates) {
      const r = p === root ? 25 : p.id ? 11 : p.d ? 14 : 18;
      const x = p.left, y = p.top;
      if (p !== selected && (p.rad < (p.id ? 3 : p.d ? 9 : 12) || !free(x-r,y-r,x+r,y+r))) continue;
      boxes.push([x-r-3,y-r-3,x+r+3,y+r+3]);
      const item = controls.get(p) || mark(p);
      keep.add(p);
      item.style.transform = "translate(" + x + "px," + y + "px) translate(-50%,-50%)";
      item.setAttribute("aria-current",String(p === selected));
      item.classList.toggle("is-current",p === selected);
    }
    for (const [p,item] of controls) {
      if (!keep.has(p)) { item.remove(); controls.delete(p); }
    }
    for (const p of nodes) {
      if (p.visible && !keep.has(p)) boxes.push([p.left-p.rad,p.top-p.rad,p.left+p.rad,p.top+p.rad]);
    }
    for (const p of keep) {
      const item = controls.get(p), caption = item.lastElementChild;
      const r = p === root ? 25 : p.id ? 11 : p.d ? 14 : 18;
      const size = p.captionWidth;
      const x = clamp(p.left-size/2,3,w-size-3);
      const options = [[x,p.top+r+5],[x,p.top-r-47],[p.left+r+6,p.top-21],[p.left-r-size-6,p.top-21]];
      const pos = options.find(([l,y]) => l>=1 && y>=1 && l+size<w && y+42<h && free(l,y,l+size,y+42));
      caption.hidden = !pos;
      if (pos) {
        boxes.push([pos[0]-2,pos[1]-2,pos[0]+size+2,pos[1]+44]);
        caption.style.cssText = "width:"+size+"px;left:"+(pos[0]-p.left+r)+"px;top:"+(pos[1]-p.top+r)+"px";
      }
    }
    get("fit").textContent = Math.round(zoom*100).toLocaleString("en-US") + "%";
    get("minus").disabled = zoom <= .5;
    get("plus").disabled = zoom >= limit;
  }
  function repaint() {
    cx = clamp(cx,-1,1);
    cy = clamp(cy,-1,1);
    tip.hidden = true;
    if (!frame) frame = requestAnimationFrame(draw);
  }
  function resize() {
    w = stage.clientWidth;
    h = stage.clientHeight;
    if (!w || !h) return;
    const dpr = Math.min(2,window.devicePixelRatio || 1);
    canvas.width = Math.round(w*dpr);
    canvas.height = Math.round(h*dpr);
    ctx.setTransform(dpr,0,0,dpr,0,0);
    rx = Math.max(1,w/2 - Math.min(80,w*.12));
    ry = Math.max(1,h/2 - Math.min(70,h*.13));
    limit = 16;
    for (const p of nodes) {
      p.u = w >= h ? p.x : -p.y;
      p.v = w >= h ? p.y : p.x;
      if (p.spacing) limit = Math.max(limit, Math.ceil(44/(Math.min(rx,ry)*p.spacing)));
    }
    repaint();
  }
  function fit() {
    zoom = 1;
    cx = cy = 0;
    repaint();
  }
  function select(g,d,review,entering) {
    selected = index.get(d || g);
    reviewing = review;
    if (entering || (!selected && !review) || selected === root) return fit();
    let left=1,right=-1,top=1,bottom=-1;
    for (const p of nodes) {
      if (!hit(p)) continue;
      left = Math.min(left,p.u);
      right = Math.max(right,p.u);
      top = Math.min(top,p.v);
      bottom = Math.max(bottom,p.v);
    }
    cx = (left+right)/2;
    cy = (top+bottom)/2;
    zoom = clamp(Math.min(2/Math.max(.01,right-left),2/Math.max(.01,bottom-top)),1,selected ? 5 : 3);
    repaint();
  }
  function magnify(factor, anchor={x:w/2,y:h/2}, to=anchor) {
    const next = clamp(zoom*factor,.5,limit);
    cx += ((anchor.x-w/2)/zoom - (to.x-w/2)/next)/rx;
    cy += ((anchor.y-h/2)/zoom - (to.y-h/2)/next)/ry;
    zoom = next;
    repaint();
  }
  function nearest({x,y}) {
    let best, distance = 12;
    for (const p of nodes) {
      if (!p.visible) continue;
      const delta = Math.hypot(p.left-x,p.top-y);
      if (delta < distance) { distance = delta; best = p; }
    }
    return best;
  }
  stage.addEventListener("wheel",e => {
    if (!active()) return;
    e.preventDefault();
    const unit = e.deltaMode === 1 ? 16 : e.deltaMode === 2 ? h : 1;
    magnify(Math.exp(clamp(-e.deltaY*unit*(e.ctrlKey ? .01 : .002),-.65,.65)),point(e));
  },{passive:false});
  const pointers = new Map();
  let moved = false, origin;
  function gesture() {
    const [a,b] = pointers.values();
    return b ? {x:(a.x+b.x)/2,y:(a.y+b.y)/2,length:Math.max(1,Math.hypot(b.x-a.x,b.y-a.y))} : a;
  }
  stage.addEventListener("pointerdown",e => {
    if (!active() || e.button) return;
    if (!pointers.size) { moved = false; origin = point(e); }
    else moved = true;
    pointers.set(e.pointerId,point(e));
    (e.target.closest("button") || stage).setPointerCapture(e.pointerId);
    tip.hidden = true;
  });
  stage.addEventListener("pointermove",e => {
    if (!active()) return;
    const now = point(e);
    if (!pointers.has(e.pointerId)) {
      if (pointers.size || e.pointerType !== "mouse") return;
      const p = e.target.closest("button") ? null : nearest(now);
      tip.hidden = !p;
      if (p) {
        tip.textContent = label(p) + " · " + hint(p);
        tip.style.left = clamp(now.x+14,4,w-tip.offsetWidth-4) + "px";
        tip.style.top = Math.max(1,now.y-tip.offsetHeight-14) + "px";
      }
      return;
    }
    if (!moved && Math.hypot(now.x-origin.x,now.y-origin.y) < 4) return;
    moved = true;
    if (!stage.hasPointerCapture(e.pointerId)) stage.setPointerCapture(e.pointerId);
    const prev = gesture();
    pointers.set(e.pointerId,now);
    const current = gesture();
    magnify(prev.length ? current.length/prev.length : 1,prev,current);
  });
  stage.addEventListener("pointerleave",() => { tip.hidden = true; });
  const release = e => pointers.delete(e.pointerId);
  for (const event of ["pointerup","pointercancel"]) stage.addEventListener(event,release);
  stage.addEventListener("lostpointercapture",e => { if (e.target === stage) release(e); });
  stage.addEventListener("click",e => {
    if (!active() || !e.detail) return;
    if (moved) return e.stopPropagation();
    if (!e.target.closest("button")) {
      const pos = point(e), p = nearest(pos);
      if (p && p.id && p.rad < 3) magnify(2,pos);
      else if (p) activate(p);
    }
  },true);
  function hide() {
    pointers.clear();
    if (frame) cancelAnimationFrame(frame);
    frame = null;
    tip.hidden = true;
  }
  return {resize,select,magnify,fit,hide};
}
