/* Asset relationship graph. Rows stay in their report branch; nothing here proves ownership. */

function orbitHostKey(raw) {
  // One host is one node: drop scheme, path and port (the port stays a service).
  let value = String(raw == null ? "" : raw).trim();
  if (!value) return "";
  value = value.replace(/^[a-z][a-z0-9+.-]*:\/\//i, "");
  value = value.replace(/\/.*$/, "");
  value = value.replace(/:\d+$/, "");
  return value.toLowerCase();
}

function orbitModel({groups, cell, labels, t}) {
  const branches = [];
  const domains = new Set(), hosts = new Set(), ips = new Set();
  let rowsTotal = 0;
  for (const g of groups) {
    for (const d of g.domains) {
      if (!d.rows || !d.rows.length) continue;
      if (d.name) domains.add(d.name);
      const byHost = new Map();
      for (const id of d.rows) {
        const raw = cell(id, "host") || cell(id, "ip") || "#" + id;
        const key = orbitHostKey(raw) || String(raw).toLowerCase();
        if (!byHost.has(key)) byHost.set(key, {name: key, rows: [], ips: new Set(), services: []});
        const host = byHost.get(key);
        host.rows.push(id);
        const ip = cell(id, "ip");
        if (ip) { host.ips.add(ip); ips.add(ip); }
        const protocol = cell(id, "protocol"), port = cell(id, "port");
        const label = [protocol, port].filter(Boolean).join(" / ");
        host.services.push({id, protocol, port, label: label || "#" + id, title: cell(id, "title")});
      }
      const hostList = [...byHost.values()]
        .sort((a, b) => b.rows.length - a.rows.length || a.name.localeCompare(b.name));
      hostList.forEach(h => hosts.add(h.name));
      const ipOnly = hostList.every(h => /^\d{1,3}(\.\d{1,3}){3}$/.test(h.name));
      const missingDomain = !d.name;
      const kind = g.kind || "other";
      const category = (kind === "shared" || kind === "conflict") ? "review"
        : kind === "unmatched" ? (missingDomain ? "nodomain" : "unmatched") : "linked";
      const entities = [];
      for (const index of d.related || []) {
        const entity = groups[index];
        const name = entity ? (entity.name || entity.label || "") : "";
        if (name && !entities.includes(name)) entities.push(name);
      }
      const branch = {
        g, d, kind, category, rows: d.rows, note: d.note || "", key: d.name || "", ipOnly,
        name: missingDomain ? (ipOnly ? t("无域名的 IP 资产","IP assets without domain") : t("无域名记录","Rows without a domain")) : d.name,
        hosts: hostList, entities,
        status: category === "review" ? t("待人工复核","Review needed")
          : category === "unmatched" ? t("未匹配主体","No matching entity")
          : category === "nodomain" ? t("无域名","No domain")
          : (labels.linked || t("已关联","Linked")),
      };
      hostList.forEach(h => { h.parent = branch; });
      rowsTotal += d.rows.length;
      branches.push(branch);
    }
  }
  return {branches, totals: {domains: domains.size, hosts: hosts.size, ips: ips.size, rows: rowsTotal}};
}

function createAtlas({get,el,button,svg,subject,groups,t,cell,rowTitle,rowHint,records,count,showRows,
                      listEntry,results,search,setPanel,labels}) {
  const root = get("atlas"), shell = get("shell");
  const left = el("div","orbit-view"), info = el("div","orbit-info");
  info.id = "orbit-info";
  const statusLabels = Object.assign({linked:t("已关联","Linked")}, labels || {});
  const model = orbitModel({groups, cell, labels: statusLabels, t});
  const single = model.branches.length === 1 && model.branches[0].key;
  const caption = subject || (single ? model.branches[0].key : "") || t("报告资产","Report inventory");
  const meta = {
    review: {color:"#c67933", title:t("待人工复核","Review needed"), short:t("待人工复核","Review needed")},
    linked: {color:"#0d9892", title:t("已关联主体","Linked entities"), short:t("已关联","Linked")},
    unmatched: {color:"#5476ce", title:t("未匹配主体 · 其他域名","No matching entity · other domains"), short:t("未匹配主体","No matching entity")},
    nodomain: {color:"#9160ba", title:t("无域名记录","No-domain rows"), short:t("无域名","No domain")},
  };
  const sections = ["review","linked","unmatched","nodomain"]
    .map(key => ({key, branches: model.branches.filter(branch => branch.category === key)}))
    .filter(section => section.branches.length);
  const state = {mode: 0, selected: null};
  const largest = [...model.branches].sort((a, b) => b.rows.length - a.rows.length)[0] || null;

  const head = el("div","orbit-head");
  const heading = el("div");
  const sub = el("div","orbit-sub");
  heading.append(
    el("div","orbit-kicker", subject ? t("查询主体","QUERY SUBJECT") : "ASSET RELATIONS"),
    el("strong","", caption), sub);
  const names = [t("域名","Domains"),t("主机","Hosts"),t("记录","Rows")];
  const tabs = names.map((name, index) => button("", name, () => setMode(index)));
  const modes = el("div","orbit-modes");
  modes.append(...tabs);
  head.append(heading, modes);

  const stage = el("div","orbit-stage");
  const canvas = svg("svg",{role:"group","aria-label":t("资产关系图谱","Asset graph")});
  stage.append(canvas);
  const footer = el("div","orbit-footer");
  const tools = el("div","orbit-controls");
  let zoom = 1, dx = 0, dy = 0, baseScale = 1, moved = false, drag = null;
  let world, linesLayer, nodesLayer;
  const bbox = {x0: 0, y0: 0, x1: 0, y1: 0};
  const minus = button("","−",() => magnify(.8));
  const plus = button("","+",() => magnify(1.25));
  const zoomText = button("","",() => { resetView(); position(); });
  [minus, plus, zoomText].forEach((item, index) => item.setAttribute("aria-label",
    [t("缩小","Zoom out"),t("放大","Zoom in"),t("还原视图","Reset view")][index]));
  tools.append(minus, zoomText, plus);
  const legend = el("div","orbit-legend");
  for (const section of sections) {
    const item = el("span"), dot = el("i");
    dot.style.background = meta[section.key].color;
    item.append(dot, meta[section.key].short);
    legend.append(item);
  }
  footer.append(tools, el("span","orbit-help",t("点击 ＋ 展开 · 点击 − 收起 · 拖动平移","Select + to expand or − to collapse · Drag to pan")), legend);

  left.append(head, stage, footer);
  root.replaceChildren(left, info);

  function position() {
    const W = stage.clientWidth, H = stage.clientHeight;
    if (!W || !H || !world) return;
    const scale = baseScale * zoom;
    const cx = (bbox.x0 + bbox.x1) / 2, cy = (bbox.y0 + bbox.y1) / 2;
    world.setAttribute("transform",
      "translate(" + (W / 2 + dx - cx * scale) + " " + (H / 2 + dy - cy * scale) + ") scale(" + scale + ")");
    zoomText.textContent = Math.round(zoom * 100) + "%";
    minus.disabled = zoom <= .5; plus.disabled = zoom >= 6;
  }
  function magnify(factor) {
    zoom = Math.min(6, Math.max(.5, zoom * factor));
    position();
  }
  function resetView() { zoom = 1; dx = 0; dy = 0; }
  stage.addEventListener("wheel", event => {
    event.preventDefault();
    zoom = Math.min(6, Math.max(.5, zoom * Math.exp(-event.deltaY * .0016)));
    position();
  }, {passive: false});
  stage.addEventListener("pointerdown", event => {
    if (event.button || !event.isPrimary) return;
    moved = false; drag = [event.clientX - dx, event.clientY - dy];
  });
  stage.addEventListener("pointermove", event => {
    if (!drag || !event.isPrimary) return;
    if (!moved && Math.hypot(event.clientX - drag[0] - dx, event.clientY - drag[1] - dy) < 4) return;
    if (!moved && event.buttons) stage.setPointerCapture(event.pointerId);
    moved = true;
    dx = event.clientX - drag[0]; dy = event.clientY - drag[1];
    position();
  });
  stage.addEventListener("pointerleave", () => { if (!moved) drag=null; });
  stage.addEventListener("pointerup", () => { drag = null; });
  stage.addEventListener("pointercancel", () => { drag = null; });

  function drawText(parent, value, x, y, opts) {
    const node = svg("text", {x, y, "font-size": opts.size, "font-weight": opts.weight || 450,
      fill: opts.fill || "#123650", "text-anchor": opts.anchor || "start"});
    node.textContent = value;
    parent.append(node);
    if (opts.max) {
      const chars = Array.from(value);
      let length = chars.length;
      if (node.getComputedTextLength() > opts.max) {
        while (length > 1 && node.getComputedTextLength() > opts.max) {
          length--;
          node.textContent = chars.slice(0, length).join("") + "…";
        }
      }
    }
    return node;
  }
  function curve(fromX, fromY, toX, toY, color, opacity, width) {
    const gap = toX - fromX;
    linesLayer.append(svg("path", {
      d: "M" + fromX + " " + fromY + " C" + (fromX + gap * .5) + " " + fromY + " " +
         (toX - gap * .45) + " " + toY + " " + toX + " " + toY,
      fill: "none", stroke: color, "stroke-linecap": "round",
      "stroke-width": width || 1.5, opacity: opacity == null ? .5 : opacity,
    }));
  }
  function branchSubtitle(branch) {
    if (branch.category === "review") return t("待人工复核","Review needed");
    if (branch.category === "linked") return t("已关联主体","Linked entity");
    if (branch.category === "unmatched") return t("未匹配主体","No matching entity");
    return branch.ipOnly ? t("无域名 · IP 直连","No domain · IP only") : t("无域名","No domain");
  }
  function serviceSummary(host) {
    const services = [...new Set(host.services.map(service => service.label))];
    return services.slice(0, 3).join(" · ") + (services.length > 3 ? " +" + (services.length - 3) : "");
  }
  function drawHub(captionText) {
    const hub = svg("g", {class: "orbit-hub", role: "button", tabindex: 0,
      "aria-label": t("返回全部分支","Back to all branches")});
    for (const r of [43, 34, 28]) {
      hub.append(svg("circle", {r, stroke: r === 28 ? "white" : "#58abac", "stroke-width": r === 28 ? 2 : 1,
        "stroke-opacity": r === 28 ? 1 : .36, fill: r === 28 ? "#0b6e76" : "#dff5f3", "fill-opacity": r === 28 ? 1 : .55}));
    }
    hub.append(svg("path", {d: "M0 -13L13 -6L0 1L-13 -6ZM-13 0L0 7L13 0M-13 6L0 13L13 6",
      stroke: "white", "stroke-width": 1.9, "stroke-linejoin": "round", "stroke-linecap": "round", fill: "none"}));
    hub.addEventListener("click", () => { if (!moved) overview(); });
    hub.addEventListener("keydown", event => {
      if (event.key === "Enter" || event.key === " ") { event.preventDefault(); overview(); }
    });
    nodesLayer.append(hub);
    const label = svg("g", {});
    drawText(label, captionText || caption, 0, 62, {size: 15, weight: 650, fill: "#123650", anchor: "middle", max: 170});
    drawText(label, count(model.totals.rows), 0, 80, {size: 11.5, fill: "#5f7a89", anchor: "middle", max: 170});
    nodesLayer.append(label);
  }
  // Keep a window at each depth. Opening a leaf must not lose the parent's page.
  const offsets = new Map();
  let previousNodes = new Set();
  const domains = [...model.branches].sort((a,b)=>b.rows.length-a.rows.length);
  const pager = el("div","orbit-controls orbit-pages");
  const pageText = el("span");
  let pageOwner, pageSize, pageItems;
  function turn(delta) {
    offsets.set(pageOwner,offsets.get(pageOwner)+delta*pageSize);
    if (state.selected?.type==="record") selectHost(state.selected.branch,state.selected.host);
    else { resetView(); draw(); }
  }
  const prev=button("","‹",()=>turn(-1)), next=button("","›",()=>turn(1));
  prev.setAttribute("aria-label",t("上一页","Previous page"));
  next.setAttribute("aria-label",t("下一页","Next page"));
  pager.append(prev,pageText,next);
  const back=button("orbit-back",t("‹ 收起一级","‹ Back"),()=>{
    if(state.selected?.host) selectBranch(state.selected.branch);
    else overview();
  });
  footer.append(back,pager);
  function windowOf(owner, items, limit, active) {
    let index=active ? items.indexOf(active) : offsets.get(owner)||0;
    const start=Math.floor(Math.max(0,index)/limit)*limit;
    offsets.set(owner,start);
    pageOwner=owner; pageSize=limit; pageItems=items.length;
    return items.slice(start,start+limit);
  }

  function renderScene() {
    const W=stage.clientWidth, H=stage.clientHeight;
    if (!W || !H) return;
    canvas.replaceChildren();
    world=svg("g",{});
    canvas.append(world);
    linesLayer=svg("g",{});
    nodesLayer=svg("g",{});
    world.append(linesLayer,nodesLayer);
    const selected=state.selected;
    const currentNodes=new Set();
    const branch=selected?.branch, host=selected?.host;
    const narrow=W<580;
    const rows=Math.max(3,Math.min(9,Math.floor((H-26)/62)));
    const width=narrow ? Math.min(200,W*.56) : Math.min(201,Math.max(158,W*.24));
    const gap=narrow?48:63;
    const first=windowOf(model,domains,narrow?rows:2*Math.min(6,rows),branch);
    const sideOf=i=>narrow || first.length===1 || i%2===0 ? 1 : -1;
    const side=sideOf(first.indexOf(branch));
    const visibleHosts=branch ? windowOf(branch,branch.hosts,rows,host) : [];
    const hosts=host && (host.services.length>1 || narrow) ? [host] : visibleHosts;
    const services=host ? windowOf(host,host.services,rows,selected.service) : [];
    back.hidden=!branch;
    pager.hidden=pageItems<=pageSize;
    const start=offsets.get(pageOwner);
    prev.disabled=start===0;
    next.disabled=start+pageSize>=pageItems;
    pageText.textContent=names[state.mode]+"  "+(1+start/pageSize)+" / "+Math.ceil(pageItems/pageSize);
    const heights=new Map();
    function children(item) {
      if (item===branch) return hosts;
      if (item===host) return services;
      return [];
    }
    function slots(item) {
      if (!heights.has(item)) heights.set(item,Math.max(1,children(item).reduce((n,c)=>n+slots(c),0)));
      return heights.get(item);
    }
    let minX=-86,maxX=86,minY=-48,maxY=88;
    function fan(items,dir,fromX,fromY,depth,color,space) {
      const total=items.reduce((sum,item)=>sum+slots(item),0);
      const step=Math.min(depth?85:120,space/total);
      let cursor=fromY-total*step/2;
      for (const [index,item] of items.entries()) {
        const span=step*slots(item), y=cursor+span/2;
        cursor+=span;
        const open=item===branch || item===host;
        const chosen=open || item===selected?.service;
        const tint=color || meta[item.category].color;
        const bend=depth || narrow ? 0 : 38*(1-Math.pow((y-fromY)/(space/2),2));
        const x=fromX+dir*(gap+bend+(depth?0:34));
        const end=x+dir*width;
        minX=Math.min(minX,end-12);maxX=Math.max(maxX,end+12);
        minY=Math.min(minY,y-30);maxY=Math.max(maxY,y+30);
        curve(fromX,fromY,x,y,tint,chosen ? .92 : .58,chosen?2.8:1.8);
        const name=depth===2 ? item.label : item.name;
        const hint=depth===0 ? branchSubtitle(item)+" · "+count(item.rows.length)
          : depth===1 ? serviceSummary(item) || count(item.rows.length)
          : "#"+item.id+" · "+(item.title || cell(item.id,"ip"));
        const g=svg("g",{class:"orbit-pin orbit-twig",role:"button",tabindex:0,
          transform:"translate("+x+" "+y+")","aria-label":name+" · "+hint});
        if (depth<2) g.setAttribute("aria-expanded",String(open));
        else g.setAttribute("aria-pressed",String(chosen));
        nodesLayer.append(g);
        const tip=svg("title",{});
        tip.textContent=name+" · "+hint;
        currentNodes.add(item);
        const fresh=!previousNodes.has(item);
        const inner=svg("g",{class:fresh?"orbit-sprout":""});
        if (fresh) {
          const line=linesLayer.lastChild;
          line.setAttribute("pathLength",1);
          line.classList.add("orbit-grow");
          const delay=Math.min(180,index*30);
          line.style.animationDelay=delay+"ms";
          inner.style.animationDelay=(delay+95)+"ms";
        }
        g.append(tip,inner);
        inner.append(svg("rect",{x:dir>0?-10:10-width,y:-26,width,height:52,rx:12,
          fill:chosen?"#def1f0":"transparent"}));
        inner.append(svg("path",{d:"M0 0H"+(dir*(width-12)),stroke:tint,"stroke-width":1.5,opacity:.68}),
          svg("circle",{r:8,fill:chosen?tint:"white",stroke:tint,"stroke-width":1.7}));
        if (depth<2) inner.append(svg("path",{d:open?"M-4 0H4":"M-4 0H4M0 -4V4",
          stroke:open?"white":tint,"stroke-width":1.6,"stroke-linecap":"round"}));
        else inner.append(svg("circle",{r:3.5,fill:tint}));
        const options={max:width-30,anchor:dir>0?"start":"end"};
        drawText(inner,name,dir*15,-6,{...options,size:14,weight:650});
        drawText(inner,hint,dir*15,17,{...options,size:12,fill:"#476379"});
        function toggle() {
          if (!depth) open ? overview() : selectBranch(item);
          else if (depth===1) open ? selectBranch(branch) : selectHost(branch,item);
          else selectRecord(branch,host,item);
        }
        g.onclick=e=>{if (!moved || !e.detail) toggle();};
        g.onkeydown=e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();toggle();}};
        if (open) fan(children(item),dir,end-dir*12,y,depth+1,tint,span);
      }
    }
    for (const dir of [-1,1]) {
      // Reserve the open side for its descendants. Siblings return on collapse.
      if (host && dir!==side) continue;
      const items=branch && dir===side ? [branch] : first.filter((_,i)=>sideOf(i)===dir);
      fan(items,dir,0,0,0,null,Math.max(H-22,items.reduce((n,b)=>n+slots(b),0)*61));
    }
    previousNodes=currentNodes;
    drawHub();
    // Keep the open path readable. In narrow windows pan to its newest leaves.
    baseScale=Math.max(.88,Math.min(1,(W-16)/(maxX-minX),(H-16)/(maxY-minY)));
    const visible=W/baseScale;
    if (maxX-minX>visible) {
      if (side>0) minX=maxX-visible;
      else maxX=minX+visible;
    }
    Object.assign(bbox,{x0:minX,x1:maxX,y0:minY,y1:maxY});
  }

  function branchRow(branch) {
    const item = button("orbit-branch","",() => selectBranch(branch));
    item.style.setProperty("--branch", meta[branch.category].color);
    item.title = branch.name + " · " + branch.status;
    item.setAttribute("aria-pressed", String(!!state.selected && state.selected.branch === branch));
    item.append(el("span","", branch.name), el("b","", branch.rows.length.toLocaleString("en-US")));
    return item;
  }
  function badge(branch) {
    const item = el("span","orbit-badge", branch.status);
    item.dataset.state = branch.category === "review" ? "review"
      : branch.category === "unmatched" ? "no_match"
      : branch.category === "nodomain" ? "insufficient" : "linked";
    return item;
  }
  function serviceList(host, branch) {
    const list = el("ul","orbit-services");
    for (const service of host.services) {
      const li = el("li");
      const row = button("orbit-service","",() => selectRecord(branch, host, service));
      row.append(el("span","", service.label), el("small","", service.title || rowTitle(service.id)));
      li.append(row);
      list.append(li);
    }
    return list;
  }
  function detailCard() {
    const card = el("div","orbit-card");
    card.append(el("div","orbit-label", t("节点详情","Node details")));
    const node = state.selected;
    if (!node) {
      card.firstChild.textContent=t("阅读说明","Reading the graph");
      card.append(el("p","",t("按匹配状态分组。同一域名可对应多个分支，无域名记录单独列出。",
        "Branches are grouped by match status. A domain can appear in multiple branches. Rows without a domain are listed separately.")),
        el("p","orbit-note", t("层级与字段匹配均不证明资产归属；共享线索单独待复核。",
                               "Grouping and field matches never prove ownership; shared evidence stays pending review.")));
      return card;
    }
    const branch = node.branch;
    if (node.type === "branch") {
      const title = el("div","orbit-card-head");
      title.append(el("strong","", branch.name), badge(branch));
      card.append(title, el("p","orbit-path", caption + " › " + branch.name));
      if (branch.note) card.append(el("p","", branch.note));
      if (branch.entities.length) card.append(el("p","", t("涉及主体：","Entities listed: ") + branch.entities.join("、")));
      card.append(el("p","", count(branch.rows.length) + " · " + branch.hosts.length + t(" 个主机", " hosts")));
      card.append(button("orbit-link", t("查看原表","View table") + " · " + count(branch.rows.length) + " ↗",
        () => showRows(branch.name, branch.rows)));
    } else if (node.type === "host") {
      const host = node.host;
      const title = el("div","orbit-card-head");
      title.append(el("strong","", host.name));
      card.append(title, el("p","orbit-path", caption + " › " + branch.name + " › " + host.name));
      if (host.ips.size) card.append(el("p","", "IP · " + [...host.ips].join("、")));
      card.append(el("p","", count(host.rows.length) + " · " + host.services.length + t(" 个服务", " services")));
      card.append(serviceList(host, branch));
      card.append(button("orbit-link", t("查看原表","View table") + " · " + count(host.rows.length) + " ↗",
        () => showRows(host.name, host.rows)));
    } else {
      const service = node.service, host = node.host;
      const title = el("div","orbit-card-head");
      title.append(el("strong","", service.label));
      card.append(title, el("p","orbit-path", caption + " › " + branch.name + " › " + host.name + " › " + service.label));
      card.append(el("p","", t("记录 ","Row ") + rowHint(service.id)));
      for (const key of ["ip","protocol","port","title"]) {
        const value = cell(service.id, key);
        if (value) card.append(el("p","", key + " · " + value));
      }
      card.append(button("orbit-link", t("查看原表","View table") + " · " + count(1) + " ↗",
        () => showRows("#" + service.id + " · " + (service.title || host.name), [service.id])));
    }
    return card;
  }
  function statBlock() {
    const box = el("div","orbit-stats");
    for (const [label, value, hint] of [
      [t("域名","Domains"), model.totals.domains, ""],
      [t("主机","Hosts"), model.totals.hosts, t("按主机名归并（忽略 http(s)://、路径与端口）","Hostnames merged, ignoring scheme, path and port")],
      ["IP", model.totals.ips, ""],
      [t("记录","Rows"), records.length, ""],
    ]) {
      const item = el("div");
      if (hint) item.title = hint;
      item.append(el("strong","", value.toLocaleString("en-US")), el("span","", label));
      box.append(item);
    }
    return box;
  }
  function updateSub() {
    const node = state.selected;
    if (state.mode === 0 || !node) {
      sub.textContent = t(
        "全部分支 · " + model.totals.rows.toLocaleString("en-US") + " 条记录 · " + model.branches.length + " 个分支 · " + model.totals.hosts.toLocaleString("en-US") + " 个主机",
        "All branches · " + model.totals.rows.toLocaleString("en-US") + " rows · " + model.branches.length + " branches · " + model.totals.hosts.toLocaleString("en-US") + " hosts");
    } else if (node.type === "branch") {
      sub.textContent = caption + " › " + node.branch.name + " · " + count(node.branch.rows.length) + " · " + node.branch.hosts.length + t(" 个主机", " hosts");
    } else if (node.type === "host") {
      sub.textContent = caption + " › " + node.branch.name + " › " + node.host.name + " · " + count(node.host.rows.length);
    } else {
      sub.textContent = caption + " › " + node.branch.name + " › " + node.host.name + " › " + node.service.label;
    }
  }
  const expanded = new Set();
  function inspect() {
    const scroll = info.scrollTop;
    info.replaceChildren();
    const branchesHeader = el("div","orbit-label", t("关系分支","Branches"));
    branchesHeader.append(button("", t("全部","All"), () => overview()));
    const list = [branchesHeader];
    for (const section of sections) {
      const group=el("details","orbit-fold");
      const summary=el("summary");
      const total=section.branches.reduce((sum,b)=>sum+b.rows.length,0);
      summary.append(el("strong","",meta[section.key].short),el("span","",count(total)));
      group.style.setProperty("--branch",meta[section.key].color);
      group.style.setProperty("--share",100*total/model.totals.rows+"%");
      group.open=expanded.has(section.key) || state.selected?.branch.category===section.key;
      group.ontoggle=()=>{
        if (!group.isConnected) return;
        if (group.open) expanded.add(section.key);
        else expanded.delete(section.key);
      };
      group.append(summary);
      for (const branch of section.branches) group.append(branchRow(branch));
      list.push(group);
    }
    const parts = [];
    if (state.selected) parts.push(detailCard());
    parts.push(el("div","orbit-label", t("表内统计","Inventory totals")), statBlock(), ...list);
    if (!state.selected) parts.push(detailCard());
    info.append(...parts);
    info.scrollTop = state.selected ? 0 : scroll;
  }

  function draw() {
    if (root.hidden) return;
    updateSub();
    renderScene();
    position();
    tabs.forEach((tab, index) => tab.setAttribute("aria-pressed", String(state.mode === index)));
    inspect();
  }

  function selectBranch(branch) {
    state.mode = 1;
    state.selected = {type: "branch", branch};
    resetView(); draw(); info.scrollTop = 0;
  }
  function selectHost(branch, host) {
    state.mode = 2;
    state.selected = {type: "host", branch, host};
    resetView(); draw(); info.scrollTop = 0;
  }
  function selectRecord(branch, host, service) {
    state.mode = 2;
    state.selected = {type: "record", branch, host, service};
    resetView(); draw(); info.scrollTop = 0;
  }
  function overview() {
    state.mode = 0;
    state.selected = null;
    resetView(); draw(); info.scrollTop = 0;
  }
  function setMode(mode) {
    state.mode = mode;
    if (mode === 0) {
      state.selected = null;
    } else if (mode === 1) {
      if (!state.selected || state.selected.type !== "branch") {
        const branch = state.selected?.branch || largest;
        if (branch) state.selected = {type: "branch", branch};
      }
    } else if (mode === 2) {
      if (!state.selected || state.selected.type === "branch") {
        const branch = state.selected?.branch || largest;
        if (branch) state.selected = {type: "host", branch, host: branch.hosts[0]};
      }
    }
    resetView(); draw();
  }

  function find(term) {
    let found = 0;
    const add = (name, hint, action) => { listEntry(results, name, hint, action); found++; };
    for (const branch of model.branches) {
      if ((branch.name + " " + branch.key + " " + branch.status).toLowerCase().includes(term)) {
        add(branch.name, branch.status + " · " + count(branch.rows.length), () => selectBranch(branch));
      }
      for (const host of branch.hosts) {
        if (host.name.toLowerCase().includes(term) || [...host.ips].some(ip => ip.toLowerCase().includes(term))) {
          add(host.name, branch.name, () => selectHost(branch, host));
        }
        for (const service of host.services) {
          const text = [service.title, service.label, host.name].join(" ").toLowerCase();
          if (text.includes(term)) {
            add(host.name + " · " + service.label, rowHint(service.id),
              () => selectRecord(branch, host, service));
          }
          if (found >= 100) return;
        }
        if (found >= 100) return;
      }
      if (found >= 100) return;
    }
    if (!found) results.append(el("p","", t("没有匹配的节点","No matching nodes")));
  }

  if ("ResizeObserver" in window) new ResizeObserver(()=>{if (!root.hidden) {renderScene();position();}}).observe(stage);
  return {draw, find};
}
