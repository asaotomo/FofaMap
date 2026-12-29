/* One local report. Use original row numbers even after a table sort. */
document.addEventListener("DOMContentLoaded", () => {
  const get = id => document.getElementById("map-" + id);
  const en = document.documentElement.lang === "en";
  const t = (zh, english) => en ? english : zh;
  const {subject, groups, fields, statuses, labels, usableDomain, fieldNote, breakdown} = JSON.parse(get("data").textContent);
  const table = document.getElementById("asset-table");
  const records = table ? [...table.tBodies[0].rows] : [];
  const subjects = groups.filter(g => g.name);
  const pending = groups.filter(g => !g.name);
  const shared = pending.find(g => g.kind === "shared");
  const sharedDomains = new Map(shared?.domains.filter(d => d.name).map(d => [d.name,d]));
  const conflict = pending.find(g => g.kind === "conflict");
  const conflictDomains = new Map(conflict?.domains.filter(d => d.name).map(d => [d.name,d]));
  const mains = subjects.filter(g => g.kind === "primary");
  const primary = mains.length === 1 ? mains[0] : null;
  const byIndex = new Map(subjects.filter(g => g.entity !== null).map(g => [g.entity, g]));
  const other = t("无域名", "No domain");
  const title = g => g.name || (g.kind === "unmatched" && breakdown.insufficient ? t("未归入主体","Unassigned") : g.label);
  const domainTitle = d => d.name || other;
  const amount = n => n.toLocaleString("en-US");
  const count = n => amount(n) + t(" 条记录", n === 1 ? " row" : " rows");
  const basis = {
    org: t("组织名匹配", "Organization match"), domain: t("域名匹配", "Domain match"),
    shared: t("匹配多个主体", "Multiple matches"), conflict: t("字段冲突", "Field conflict"),
    unmatched: t("未匹配", "Unmatched")
  };
  const groupRows = g => g.domains.flatMap(d => d.rows);
  for (const [index, g] of groups.entries()) {
    g.status = statuses[index];
    g.total = g.domains.reduce((n, d) => n + d.rows.length, 0);
    g.domains.forEach((d,i) => {
      const contested = sharedDomains.has(d.name) || conflictDomains.has(d.name);
      d.state = d.rows.length ? "linked" : contested ? "review" : usableDomain ? "no_match" : "insufficient";
      d.note = d.rows.length ? Object.entries(d.counts).map(([key,n]) => basis[key] + " · " + count(n)).join(" / ")
        : labels[d.state];
      const missing = g.status.missing_by_bucket?.[i] || 0;
      if (missing) {
        d.note = labels.insufficient + " · " + count(missing);
        if (missing < d.rows.length) d.note += " / " + labels.no_match + " · " + count(d.rows.length - missing);
      }
    });
  }
  const groupValue = g => g.total ? count(g.total) : labels[g.status.state];
  const domainValue = d => d.rows.length ? count(d.rows.length) : labels[d.state];
  function groupHint(g) {
    if (!g.name || (!g.total && en)) return groupValue(g);
    return g.label + " · " + groupValue(g);
  }
  function explain(g, d) {
    const state = d ? d.state : g.status.state;
    if (state === "review") {
      return t("存在重名、共享域名或字段冲突。待复核记录没有计入本节点。",
               "Ambiguous or conflicting rows are counted separately pending review.");
    }
    if (state === "no_match") {
      return d ? t("这份报告中没有按该域名分配给此主体的记录。","No rows for this domain were assigned to this entity.")
        : t("本表有可比较的字段，但没有记录能唯一匹配此主体。","Comparable values were available, but no row matched this entity uniquely.");
    }
    if (!records.length) return fieldNote;
    if (d) return t("表内没有可与该域名比较的有效域名。","The table has no usable domains to compare.");
    const reason = g.domains.length ? t("没有可用于此主体的匹配依据。","No comparable values for this entity.")
      : t("主体资料未列出可比较的域名。","No comparable domain is listed for this entity.");
    return [fieldNote,reason].filter(Boolean).join(en ? " " : "");
  }
  function el(tag, cls, text) {
    const item = document.createElement(tag);
    if (cls) item.className = cls;
    if (text != null) item.textContent = text;
    return item;
  }
  function button(cls, text, action) {
    const item = el("button", cls, text);
    item.type = "button";
    item.addEventListener("click", action);
    return item;
  }
  const cell = (id, field) => {
    const col = fields.indexOf(field);
    if (col < 0) return "";
    const node = records[id - 1].cells[col + 1];
    return node.querySelector(".muted") ? "" : node.querySelector("[data-export]")?.dataset.export || node.textContent.trim();
  };
  const rowTitle = id => cell(id,"host") || cell(id,"ip") || cell(id,"title") || t("记录 ", "Row ") + id;
  const rowHint = id => "#" + id + t(" · 置信度 ", " · ") + records[id - 1].cells[fields.length+1].textContent;
  async function showRows(name, rows) {
    if (expanded()) await exitMap();
    document.dispatchEvent(new CustomEvent("map-rows", {detail:{name, rows}}));
  }
  const shell = get("shell"), fullscreen = get("fullscreen"), panel = get("panel");
  const expanded = () => shell.classList.contains("expanded");
  const stage = get("stage"), world = get("world"), detail = get("detail");
  const search = get("search"), results = get("results");
  let review = false, group = null, domain = null, page = 0;
  let width, height, compact, scale, zoom = 1, dx = 0, dy = 0;
  let network;
  let atlas;
  const orbital = () => shell.classList.contains("orbital");
  const originalSearch = search.placeholder;
  function switchAtlas(enabled) {
    if (enabled === orbital()) return;
    shell.classList.toggle("orbital",enabled);
    get("atlas").hidden = !enabled;
    get("orbit").setAttribute("aria-pressed",enabled);
    panel.setAttribute("aria-controls", enabled ? "orbit-info" : "map-detail");
    search.value = "";
    results.hidden = true;
    search.placeholder = enabled ? t("搜索域名、主机、IP 或标题","Domain, host, IP or title") : originalSearch;
    search.setAttribute("aria-label", search.placeholder);
    if (enabled) {
      get("home").setAttribute("aria-pressed",false);
      get("review").setAttribute("aria-pressed",false);
      if (!atlas) atlas = createAtlas({get,el,button,svg,subject,groups,t,title,domainTitle,cell,rowTitle,rowHint,
        records,count,showRows,listEntry,results,search,setPanel,labels});
      atlas.draw();
    }
  }
  get("orbit").onclick = () => switchAtlas(true);
  const homeText = get("home").textContent;
  const overview = () => review ? get("review").textContent : get("home").textContent;
  // A subject without branches has nothing to expand. Keep its neighbours in view.
  const onOverview = () => !group || !group.domains.length;
  function open(g = null, d = null, needsReview = false) {
    switchAtlas(false);
    review = g ? !g.name : needsReview;
    group = g;
    domain = d;
    page = 0;
    if (expanded()) { zoom = 1; dx = dy = 0; }
    results.hidden = true;
    search.value = "";
    render();
    (get("path").querySelector("button:last-child") || get(review ? "review" : "home")).focus({preventScroll:true});
  }
  function path() {
    const holder = get("path");
    holder.replaceChildren();
    if (expanded()) {
      const domains = new Set(groups.flatMap(g => g.domains.map(d => d.name).filter(Boolean)));
      const entities = amount(subjects.length) + t(" 个主体",subjects.length === 1 ? " entity" : " entities");
      const domainCount = amount(domains.size) + t(" 个域名",domains.size === 1 ? " domain" : " domains");
      holder.append(el("strong",group ? "map-context" : "",[entities,domainCount,count(records.length)].join(" · ")));
    }
    const crumb = (text, action) => {
      if (holder.querySelector("button")) holder.append(el("span", "", "›"));
      const item = button("", text, action);
      item.title = text;
      holder.append(item);
    };
    if (group) {
      crumb(overview(), () => open(null, null, review));
      crumb(title(group), () => open(group));
      if (domain) crumb(domainTitle(domain), () => open(group, domain));
      holder.lastElementChild.setAttribute("aria-current", "page");
    } else {
      holder.append(el("span","link-key",t("报告分组","Report group")),
        el("span","link-key solid",t("域名与记录","Domains & rows")));
      if (!expanded()) holder.append(el("span","map-tip",t("点击节点展开","Select a node to explore")));
    }
    get("home").setAttribute("aria-pressed", !review);
    get("review").setAttribute("aria-pressed", review);
  }

  // Native buttons keep the same keyboard behavior for map nodes and the text inspector.
  const icons = {
    primary:"M3 21h18M6 21V4l10-2v19m0-13h4v13M9 7h3m-3 4h3m-3 4h3",
    org:"M3 21h18M5 21V5h14v16M9 9h1m4 0h1m-6 4h1m4 0h1m-5 8v-4h4v4",
    branch:"M12 8v5m-7 3v-3h14v3M9 2h6v6H9zM2 16h6v6H2zm14 0h6v6h-6z",
    domain:"M22 12a10 10 0 1 0-20 0 10 10 0 0 0 20 0M2 12h20M12 2q-9 10 0 20 9-10 0-20",
    row:"M3 4h18v7H3zM3 14h18v7H3zM6 7.5h1M6 17.5h1",
    all:"M9 12a3 3 0 1 0 6 0 3 3 0 1 0-6 0M12 9V6m-2 8-4 4m8-4 4 4M10 2h4v4h-4zM2 17h4v4H2zm16 0h4v4h-4z",
    review:"M18 10a8 8 0 1 1-16 0 8 8 0 0 1 16 0m-2 6 6 6M10 6v5m0 3v.1"
  };
  function svg(tag, attrs) {
    const item = document.createElementNS("http://www.w3.org/2000/svg", tag);
    Object.entries(attrs).forEach(([key,value]) => item.setAttribute(key, value));
    return item;
  }
  const orgIcon = g => !g.name ? "review" : g.kind === "primary" ? "primary" :
    g.kind === "branch" ? "branch" : ["website","product","service"].includes(g.kind) ? "domain" : "org";
  function icon(type) {
    const pic = svg("svg", {viewBox:"0 0 24 24", "aria-hidden":true});
    pic.append(svg("path", {d:icons[type]}));
    return pic;
  }
  function node(point, level, type, name, hint, action, state, selected = false) {
    const item = button("map-node " + level, "", action);
    item.style.left = point.x + "px";
    item.style.top = point.y + "px";
    item.title = name + " · " + hint;
    if (state) item.dataset.state = state;
    if (selected) item.setAttribute("aria-current","true");
    const mark = el("span", "map-mark");
    mark.append(icon(type));
    item.append(mark, el("strong", "", name), el("small", "", hint));
    world.append(item);
  }
  function connect(layer, a, b, dashed) {
    layer.append(svg("line", {x1:a.x, y1:a.y, x2:b.x, y2:b.y, class:dashed ? "indirect" : "direct"}));
  }
  function position(i, size, outer) {
    const right = i % 2 === 1;
    const slots = right ? Math.floor(size / 2) : Math.ceil(size / 2);
    const index = Math.floor(i / 2);
    if (compact) {
      if (size <= 2) return {x:width/2, y:i === 0 ? 62 : height - 89};
      return {x:width * (right ? .75 : .25), y:index === 0 ? 62 : height - 89};
    }
    const y = slots === 1 ? 230 : slots === 2 ? [112, 350][index] : [68, 230, 392][index];
    const middle = slots === 3 && index === 1;
    const inset = (outer ? (middle ? 135 : 195) : middle ? 237 : 246) * width / 820;
    return {x:right ? width - inset : inset, y};
  }
  function rowNode(at, id, mini) {
    const name = rowTitle(id);
    node(at, mini ? "leaf" : "peer asset", "row", name, rowHint(id), () => showRows("#" + id + " · " + name, [id]));
  }
  function domainNode(at, g, d, mini) {
    const status = d.related.length > 1 ? t("共享 · ", "Shared · ") : "";
    const label = (d.rows.length ? status : "") + domainValue(d);
    node(at, mini ? "leaf" : "peer", "domain", domainTitle(d), label, () => open(g,d), d.state);
  }
  function draw(center, peers) {
    world.replaceChildren();
    const layer = svg("svg", {class:"map-lines", width, height, "aria-hidden":true});
    world.append(layer);
    const hub = {x:width/2, y:height/2 - 18};
    const centerCount = center ? center.total : peers.reduce((n, g) => n + g.total, 0);
    if (domain) {
      node(hub, "hub", "domain", domainTitle(domain), domainValue(domain), () => open(group), domain.state);
    } else if (center) {
      node(hub, "hub", orgIcon(center), title(center), groupHint(center),
           () => group === center ? open(null, null, review) : open(center), center.status.state, onOverview() && group === center);
    } else {
      node(hub, "hub", review ? "review" : "all", review ? t("待归类", "Needs review") : t("全部主体", "All entities"),
           centerCount ? count(centerCount) : t("暂无已关联记录","No linked rows"), () => open(null, null, review));
    }
    const pageSize = compact ? 4 : 6;
    const pages = Math.ceil(peers.length / pageSize);
    if (group && onOverview() && group !== center) page = Math.floor(peers.indexOf(group) / pageSize);
    page = Math.max(0, Math.min(page, pages - 1));
    get("pages").hidden = pages <= 1;
    get("prev").disabled = page === 0;
    get("next").disabled = page + 1 >= pages;
    get("page").textContent = (page + 1) + " / " + pages;
    const slice = peers.slice(page * pageSize, (page + 1) * pageSize);
    slice.forEach((item, i) => {
      const point = position(i, slice.length, !!domain);
      connect(layer, hub, point, onOverview());
      if (domain) {
        rowNode(point, item, false);
      } else if (!onOverview()) {
        domainNode(point, group, item, false);
        if (compact) return;
        const slots = Math.ceil((slice.length - i % 2)/2);
        const sample = item.rows.slice(0,Math.floor(6/slots));
        sample.forEach((id, j) => {
          const offset = j - (sample.length - 1)/2;
          const leaf = {x:width * (i % 2 ? .9 : .1), y:point.y + offset * 76};
          connect(layer, point, leaf, false);
          rowNode(leaf, id, true);
        });
      } else {
        node(point, "peer", orgIcon(item), title(item), groupHint(item), () => open(item), item.status.state, item === group);
        if (!compact && item.domains.length) {
          const leaf = {x:width * (i % 2 ? .9 : .1), y:point.y + (point.y - hub.y) * .14};
          connect(layer, point, leaf, false);
          domainNode(leaf, item, item.domains[0], true);
        }
      }
    });
    if (!compact && onOverview() && center) {
      center.domains.slice(0,2).forEach((d,i) => {
        const point = {x:hub.x, y:i ? height - 79 : 49};
        connect(layer, hub, point, false);
        domainNode(point, center, d, true);
      });
    }
    // A shared domain can point back to several named entities without assigning its rows twice.
    if (domain && !compact && (review || domain.related.length > 1)) {
      domain.related.slice(0,2).forEach((index,i) => {
        const related = byIndex.get(index);
        if (!related) return;
        const point = {x:hub.x, y:i ? height - 79 : 49};
        connect(layer,hub,point,true);
        node(point,"leaf",orgIcon(related), title(related), t("资料提及","Listed in notes"), () => open(related));
      });
    }
  }
  function listEntry(parent, name, hint, action) {
    const entry = button("map-entry", "", action);
    entry.append(el("span","",name), el("small","",hint));
    parent.append(entry);
  }
  function listItems(items, append) {
    const container = el("div");
    detail.append(container);
    let offset = 0;
    const next = () => {
      more.remove();
      items.slice(offset,offset + 24).forEach(item => append(item, container));
      offset += 24;
      if (offset < items.length) container.append(more);
    };
    const more = button("map-more",t("展开更多","Show more"), next);
    next();
  }
  function inspect(center, peers) {
    detail.replaceChildren();
    const head = el("div","map-intro");
    const current = domain ? domainTitle(domain) : center ? title(center) : overview();
    const context = domain ? title(group) : review && center ? t("待归类","Needs review")
      : center ? center.label : t("分组总览","Groups");
    head.append(el("small","",context), el("h3","",current));
    if (center) {
      const state = domain ? domain.state : center.status.state;
      if (center.name) {
        const badge = el("span","map-state",labels[state]);
        badge.dataset.state = state;
        head.append(badge);
      }
      const info = center.entity === null ? null : document.getElementById("entity-" + center.entity);
      const relation = info?.querySelector(".entity-relation")?.textContent;
      if (relation && !domain) head.append(el("p","",relation));
      if (info) {
        const ref = el("a","",t("查看主体资料 ↗","View entity notes ↗"));
        ref.href = "#" + info.id;
        ref.addEventListener("click", async event => {
          if (!expanded()) return;
          event.preventDefault();
          await exitMap();
          if (location.hash === ref.hash) info.scrollIntoView();
          else location.hash = ref.hash;
        });
        head.append(ref);
      }
      const n = domain ? domain.rows.length : center.total;
      if (n) {
        const label = domain ? title(center) + " / " + current : current;
        head.append(button("map-open", t("查看 " + amount(n) + " 条资产记录", "View " + count(n)) + " →",
          () => showRows(label, domain ? domain.rows : groupRows(center))));
      } else head.append(el("p","map-explain",explain(center,domain)));
      if (!domain && center.status.review_count) {
        head.append(el("p","map-explain",t("涉及 " + amount(center.status.review_count) + " 条待复核记录，单独计数。",
          count(center.status.review_count) + " pending review, counted separately.")));
        head.append(button("map-review-jump", t("查看全部待归类记录 →","See all unassigned rows →"),
          () => open(null,null,true)));
      }
    } else if (review) {
      if (fieldNote) head.append(el("p","",fieldNote));
      for (const key of ["insufficient","no_match","review"]) {
        if (breakdown[key]) head.append(el("p","map-stat", labels[key] + " · " + count(breakdown[key])));
      }
    } else if (expanded()) {
      head.append(el("p","map-stat",labels.linked + " · " + count(breakdown.linked)),
        el("p","map-stat",t("待归类","Needs review") + " · " + count(records.length-breakdown.linked)),
        el("p","map-explain",t("每条记录只计一次。虚线表示同一报告内的分组，不代表控股或资产归属。",
          "Each row appears once. Dashed lines indicate report groups, not control or ownership.")));
    }
    detail.append(head);
    if (domain) {
      if (domain.rows.length) detail.append(el("h4","",t("归类依据", "Grouping basis")), el("p","",domain.note));
      const joint = sharedDomains.get(domain.name);
      if (joint && !review) {
        listEntry(detail, t("另有共享线索","Separate shared rows"), count(joint.rows.length), () => open(shared,joint));
      }
      const disputed = conflictDomains.get(domain.name);
      if (disputed && !review) {
        listEntry(detail, t("另有字段冲突","Separate conflicting rows"), count(disputed.rows.length), () => open(conflict,disputed));
      }
      if (domain.related.length > 1 || review && domain.related.length) {
        detail.append(el("h4","",t("提及该域名的主体","Entities listing this domain")));
        for (const index of domain.related) {
          const g = byIndex.get(index);
          if (g) listEntry(detail, title(g), g.label, () => open(g));
        }
      }
      if (domain.rows.length) {
        detail.append(el("h4","",t("记录预览","Row preview") + " · " + amount(domain.rows.length)));
        listItems(domain.rows, (id,list) => {
          listEntry(list, rowTitle(id), "#" + id, () => showRows("#" + id + " · " + rowTitle(id), [id]));
        });
      }
    } else if (center) {
      if (center.domains.length) detail.append(el("h4","", t("域名分组","Domain groups") + " · " + amount(center.domains.length)));
      listItems(center.domains, (d,list) => {
        const box = el("div","map-bucket");
        listEntry(box, domainTitle(d), d.rows.length ? amount(d.rows.length) : labels[d.state], () => open(center,d));
        const joint = sharedDomains.get(d.name);
        const label = joint && !review ? t("另有共享线索 ", "Separate shared rows ") + amount(joint.rows.length)
          : (d.related.length > 1 ? t("共享 · ", "Shared · ") : "") + d.note;
        if (d.rows.length || joint) box.append(el("small","", label));
        list.append(box);
      });
      if (!group && peers.length) {
        detail.append(el("h4","",t("其他主体","Other entities") + " · " + amount(peers.length)));
        listItems(peers, (item,list) => listEntry(list, title(item), groupValue(item), () => open(item)));
      }
    } else {
      listItems(peers, (item,list) => listEntry(list, title(item), groupValue(item), () => open(item)));
    }
    detail.scrollTop = 0;
  }
  function transform() {
    const factor = scale * zoom;
    const maxX = Math.max(0, width * factor - stage.clientWidth) / 2;
    const maxY = Math.max(0, height * factor - stage.clientHeight) / 2;
    dx = Math.max(-maxX, Math.min(maxX,dx));
    dy = Math.max(-maxY, Math.min(maxY,dy));
    world.style.transform = "translate(" + dx + "px," + dy + "px) scale(" + factor + ")";
    stage.classList.toggle("zoomed", zoom > 1);
    get("fit").textContent = Math.round(zoom * 100) + "%";
    get("minus").disabled = zoom <= 1;
    get("plus").disabled = zoom >= 3;
  }
  function fit() { zoom = 1; dx = dy = 0; transform(); }
  function render(resize = false, switching = false) {
    if (orbital()) return atlas.draw();
    if (expanded()) {
      if (!network) network = createOverview({stage,groups,t,get,el,button,icon,title,groupHint,domainTitle,
        domainValue,orgIcon,rowTitle,rowHint,count,open,showRows});
      if (switching || resize) network.resize();
      if (!resize) {
        get("pages").hidden = true;
        path();
        const peers = review ? pending : [...groups].sort((a,b) => b.total-a.total);
        inspect(group,peers);
        network.select(group,domain,review,switching);
      }
      return;
    }
    const first = page * (compact ? 4 : 6);
    const oldScale = scale;
    compact = stage.clientWidth < 620;
    if (resize) page = Math.floor(first / (compact ? 4 : 6));
    width = compact ? Math.max(288, stage.clientWidth) : 820;
    height = compact ? 436 : 488;
    scale = Math.min(stage.clientWidth / width, 1.12);
    stage.style.height = Math.round(height * scale) + "px";
    world.style.width = width + "px";
    world.style.height = height + "px";
    world.classList.toggle("compact", compact);
    const pool = review ? pending : subjects;
    const root = review ? null : primary || (subjects.length === 1 ? subjects[0] : null);
    const center = onOverview() ? root : group;
    const peers = onOverview() ? pool.filter(g => g !== center) : domain ? domain.rows : group.domains;
    if (!resize || switching) path();
    draw(center, peers);
    if (!resize || switching) inspect(group || center, peers);
    if (resize) {
      dx *= scale / (oldScale || 1);
      dy *= scale / (oldScale || 1);
      transform();
      return;
    }
    fit();
  }

  // The same DOM and model serve both modes, including embedded browsers without the Fullscreen API.
  function actionText(control, value) {
    control.querySelector("span").textContent = value;
    control.title = value;
    control.setAttribute("aria-label", value);
  }
  function setPanel(show) {
    shell.classList.toggle("panel-off", !show);
    panel.setAttribute("aria-expanded",show);
    actionText(panel, show ? t("收起详情","Hide details") : t("显示详情","Show details"));
  }
  const background = [];
  function setExpanded(active) {
    if (active === expanded()) return;
    if (active) {
      // Leave the underlying report at its original scroll position and out of the tab order.
      shell.parentElement.style.minHeight = shell.parentElement.offsetHeight + "px";
      for (let node = shell; node !== document.body; node = node.parentElement) {
        for (const sibling of node.parentElement.children) {
          if (sibling !== node && !sibling.inert) {
            sibling.inert = true;
            background.push(sibling);
          }
        }
      }
    } else {
      shell.parentElement.style.minHeight = "";
      for (const sibling of background.splice(0)) sibling.inert = false;
    }
    document.documentElement.classList.toggle("map-expanded",active);
    shell.classList.toggle("expanded", active);
    get("home").textContent = active ? t("全局资产","All assets") : homeText;
    if (!active) network?.hide();
    const tight = window.innerHeight <= 580 || (window.innerWidth <= 650 && window.innerHeight < 740);
    setPanel(!active || !tight);
    fullscreen.setAttribute("aria-pressed", active);
    actionText(fullscreen, active ? t("退出全屏","Exit full screen") : t("全屏","Full screen"));
    results.hidden = true;
    render(!active, true);
    fullscreen.focus({preventScroll:true});
  }
  async function exitMap() {
    if (document.fullscreenElement === shell) {
      try { await document.exitFullscreen(); } catch { /* A browser exit may already be in flight. */ }
    }
    setExpanded(false);
  }
  fullscreen.addEventListener("click", async () => {
    if (expanded()) return exitMap();
    setExpanded(true);
    if (shell.requestFullscreen && document.fullscreenEnabled !== false) {
      try { await shell.requestFullscreen(); } catch { /* Retain the window-filling layout. */ }
    }
  });
  document.addEventListener("fullscreenchange", () => {
    if (document.fullscreenElement === shell) {
      setExpanded(true);
      render(true);
    } else if (expanded()) setExpanded(false);
  });
  document.addEventListener("keydown", event => {
    if (expanded() && event.key === "Escape") {
      event.preventDefault();
      exitMap();
    }
  });
  panel.addEventListener("click", () => {
    setPanel(shell.classList.contains("panel-off"));
    render(true);
  });

  get("home").onclick = () => open();
  get("review").onclick = () => open(null,null,true);
  function turnPage(delta) {
    if (onOverview()) group = null;
    page += delta;
    render();
  }
  get("prev").onclick = () => turnPage(-1);
  get("next").onclick = () => turnPage(1);
  get("plus").onclick = () => { if (expanded()) return network.magnify(1.25); zoom += .25; transform(); };
  get("minus").onclick = () => { if (expanded()) return network.magnify(.8); zoom -= .25; transform(); };
  get("fit").onclick = () => expanded() ? network.fit() : fit();
  get("refit").onclick = () => network.fit();
  let drag, moved = false;
  stage.addEventListener("pointerdown", event => {
    if (expanded()) return;
    if (!event.isPrimary || event.button) return;
    moved = false;
    if (zoom <= 1) return;
    (event.target.closest("button") || stage).setPointerCapture(event.pointerId);
    drag = [event.clientX - dx, event.clientY - dy];
  });
  stage.addEventListener("pointermove", event => {
    if (expanded()) return;
    if (!drag || !event.isPrimary) return;
    if (!moved && Math.hypot(event.clientX - drag[0] - dx, event.clientY - drag[1] - dy) < 5) return;
    moved = true;
    dx = event.clientX - drag[0];
    dy = event.clientY - drag[1];
    transform();
  });
  stage.addEventListener("lostpointercapture", event => { if (event.isPrimary) drag = null; });
  stage.addEventListener("click", event => {
    if (!expanded() && moved && event.detail) event.stopPropagation();
  }, true);
  world.addEventListener("focusin", event => {
    if (zoom <= 1 || !event.target.matches(":focus-visible")) return;
    dx = (width/2 - event.target.offsetLeft) * scale * zoom;
    dy = (height/2 - event.target.offsetTop) * scale * zoom;
    transform();
  });
  search.addEventListener("input", () => {
    const term = search.value.trim().toLowerCase();
    results.replaceChildren();
    results.hidden = !term;
    if (!term) return;
    if (orbital()) return atlas.find(term);
    for (const g of groups) {
      if (title(g).toLowerCase().includes(term)) listEntry(results, title(g), groupValue(g), () => open(g));
      for (const d of g.domains) {
        if (d.name.toLowerCase().includes(term)) listEntry(results, title(g) + " / " + d.name, domainValue(d), () => open(g,d));
        if (results.childElementCount >= 100) break;
      }
      if (results.childElementCount >= 100) {
        results.append(el("p","",t("已列出前 100 项，请补充关键词","First 100 results. Refine your search.")));
        break;
      }
    }
    if (!results.childElementCount) results.append(el("p","",t("没有匹配的节点","No matching nodes")));
  });
  search.addEventListener("focus", () => { if (search.value) results.hidden = false; });
  search.addEventListener("keydown", e => {
    if (e.key === "Enter") results.querySelector("button")?.click();
    if (e.key === "Escape") results.hidden = true;
  });
  document.addEventListener("click", e => { if (!e.target.closest(".map-search")) results.hidden = true; });
  for (const [index,g] of byIndex) {
    const ref = el("a","entity-jump",t("在图中查看","View on map"));
    ref.href = "#relationships";
    ref.addEventListener("click", () => open(g));
    document.querySelector("#entity-" + index + " > div")?.append(ref);
  }
  shell.hidden = false;
  render();
  if (location.hash === "#map-orbit" && !get("orbit").hidden) switchAtlas(true);
  function resizeMap() {
    if (stage.clientWidth && stage.clientHeight && !window.matchMedia("print").matches) render(true);
  }
  if ("ResizeObserver" in window) new ResizeObserver(resizeMap).observe(stage);
  else window.addEventListener("resize",resizeMap);
});
