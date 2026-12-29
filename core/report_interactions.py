"""Offline table interactions; never fetch data or change the underlying report evidence."""

TABLE_INTERACTIONS = r'''
(() => {
  const english = document.documentElement.lang === "en";
  const collator = new Intl.Collator(english ? "en" : "zh", {numeric: true, sensitivity: "base"});
  const valueOf = (cell) => {
    if (cell && !cell.childElementCount) return cell.textContent.trim();
    if (!cell || cell.querySelector(".muted")) return "";
    return (cell.querySelector("[data-export]")?.dataset.export ?? cell.innerText).trim();
  };
  const numeric = (value) => /^[+-]?\d[\d,]*(?:\.\d+)?%?$/.test(value);
  document.querySelectorAll(".table-block table").forEach((table) => {
    if (!table.tHead || !table.tBodies[0]) return;
    const body = table.tBodies[0];
    const original = [...body.rows];
    const headers = [...table.tHead.rows[0].cells];
    const confidenceColumn = headers.findIndex((header) => header.dataset.confidence === "true");
    const confidenceRanks = confidenceColumn < 0 ? null : original.map((row) => {
      const raw = row.cells[confidenceColumn]?.dataset.sort;
      const rank = Number(raw);
      return raw !== undefined && Number.isFinite(rank) ? rank : -1;
    });
    const buttons = [];
    let keys = [];
    const paintSort = () => {
      headers.forEach((header, index) => {
        const order = keys.findIndex((key) => key.column === index);
        const key = keys[order];
        header.setAttribute("aria-sort", order === 0 ? (key.direction === 1 ? "ascending" : "descending") : "none");
        buttons[index].textContent = buttons[index].dataset.label + (key ? ` ${key.direction === 1 ? "↑" : "↓"}${order + 1}` : " ↕");
      });
    };
    const showRows = (rows) => {
      const fragment = document.createDocumentFragment();
      for (const row of rows) fragment.appendChild(row);
      body.appendChild(fragment);
      paintSort();
    };
    const sortRows = () => {
      // Read each sort key once, outside the comparator, even for hidden rows.
      const columns = keys.map(({column, direction}) => ({
        direction,
        values: original.map((row) => {
          const cell = row.cells[column];
          const text = valueOf(cell);
          const explicit = cell?.dataset?.sort ?? "";
          const explicitNumber = explicit === "" ? null : Number(explicit);
          const number = explicitNumber !== null && Number.isFinite(explicitNumber)
            ? explicitNumber : numeric(text) ? Number(text.replaceAll(",", "").replace("%", "")) : null;
          return {text, number};
        }),
      }));
      const indices = original.map((_, index) => index).sort((left, right) => {
        for (const {direction, values} of columns) {
          const a = values[left], b = values[right];
          if (!a.text || !b.text) {
            if (a.text !== b.text) return a.text ? -1 : 1;
            continue;
          }
          const order = a.number !== null && b.number !== null
            ? a.number - b.number : collator.compare(a.text, b.text);
          if (order) return direction * order;
        }
        // Any tie falls back to attribution confidence, high to low.
        if (confidenceRanks) {
          const confidenceOrder = confidenceRanks[right] - confidenceRanks[left];
          if (confidenceOrder) return confidenceOrder;
        }
        return left - right;
      });
      showRows(indices.map((index) => original[index]));
    };
    headers.forEach((header, column) => {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "sort-column";
      button.dataset.label = header.textContent.trim();
      button.title = english ? "Sort; Shift+click to add a column" : "排序；按 Shift 点击可增加排序列";
      button.addEventListener("click", (event) => {
        const prior = keys.find((key) => key.column === column);
        const firstDirection = header.dataset.sortDefault === "desc" ? -1 : 1;
        const key = {column, direction: prior ? -prior.direction : firstDirection};
        if (event.shiftKey) {
          keys = prior ? keys.map((item) => item.column === column ? key : item) : [...keys, key];
        } else keys = [key];
        sortRows();
      });
      header.replaceChildren(button);
      buttons.push(button);
    });
    paintSort();
    const reset = document.querySelector(`[data-reset="${table.id}"]`);
    if (reset) reset.addEventListener("click", () => { keys = []; showRows(original); });
  });
  document.querySelectorAll(".export-column").forEach((button) => {
    button.addEventListener("click", () => {
      const table = document.getElementById(button.dataset.target);
      const select = document.getElementById(button.dataset.select);
      if (!table || !select || !table.tBodies[0]) return;
      const seen = new Set();
      const values = [];
      for (const row of table.tBodies[0].rows) {
        if (row.hidden) continue;
        // A value occupies one line; retain the original value in the report and CSV.
        const value = valueOf(row.cells[Number(select.value)]).replace(/[\r\n]+/g, " ");
        if (value && !seen.has(value)) { seen.add(value); values.push(value); }
      }
      const url = URL.createObjectURL(new Blob([values.join("\n") + (values.length ? "\n" : "")], {type:"text/plain;charset=utf-8"}));
      const link = document.createElement("a");
      link.href = url;
      link.download = "fofamap-" + select.options[select.selectedIndex].dataset.field + ".txt";
      link.click();
      URL.revokeObjectURL(url);
    });
  });
})();
'''

TABLE_INTERACTIONS += r"""
(() => {
  const filter = document.getElementById("asset-filter");
  const table = document.getElementById("asset-table");
  if (!filter || !table) return;
  const count = document.getElementById("asset-count");
  const clear = document.getElementById("clear-filters");
  const empty = document.getElementById("no-matches");
  const grades = [...document.querySelectorAll('#assets input[name="grade"]')];
  const downloads = document.querySelectorAll('#assets button[data-target="asset-table"]');
  const rows = [...table.tBodies[0].rows];
  let scope = null;
  const scroller = table.closest(".table-wrap");
  const hint = document.querySelector("#assets .scroll-hint");
  if (hint && "ResizeObserver" in window) {
    const observer = new ResizeObserver(() => { hint.hidden = scroller.scrollWidth <= scroller.clientWidth; });
    observer.observe(scroller);
    observer.observe(table);
  }
  const paint = () => {
    const needle = filter.value.trim().toLowerCase();
    const grade = grades.find(option => option.checked)?.value;
    let shown = 0;
    for (const [index, row] of rows.entries()) {
      const hidden = (scope !== null && !scope.has(index + 1)) || Boolean(grade && grade !== row.dataset.grade)
        || (needle !== "" && !row.dataset.q.includes(needle));
      if (row.hidden !== hidden) row.hidden = hidden;
      if (!hidden) shown += 1;
    }
    scroller.scrollTop = 0;
    empty.hidden = shown !== 0;
    clear.disabled = !grade && !filter.value && scope === null;
    for (const button of downloads) button.disabled = shown === 0;
    const total = scope?.size ?? rows.length;
    const unit = total === 1 && document.documentElement.lang === "en" ? "row" : count.dataset.unit;
    count.textContent = count.dataset.showing + " " + shown + " / " + total + " " + unit;
  };
  filter.addEventListener("input", paint);
  for (const option of grades) option.addEventListener("change", paint);
  const scopeBar = document.createElement("div");
  scopeBar.className = "asset-scope";
  scopeBar.hidden = true;
  const scopeName = document.createElement("strong");
  const back = document.createElement("a");
  back.href = "#relationships";
  back.textContent = document.documentElement.lang === "en" ? "↑ Back to map" : "↑ 返回图谱";
  scopeBar.append(scopeName, back);
  const setScope = (selection) => {
    scope = selection ? new Set(selection.rows) : null;
    scopeBar.hidden = !selection;
    scopeName.textContent = selection?.name ?? "";
    const totals = new Map();
    rows.forEach((row, index) => {
      if (scope && !scope.has(index + 1)) return;
      const key = row.dataset.grade;
      totals.set(key, (totals.get(key) ?? 0) + 1);
    });
    for (const option of grades) {
      const n = option.value ? totals.get(option.value) ?? 0 : scope?.size ?? rows.length;
      option.parentElement.querySelector("b").textContent = n.toLocaleString("en-US");
    }
    grades[0].checked = true;
    filter.value = "";
    scroller.scrollLeft = 0;
    paint();
    filter.focus({preventScroll: true});
  };
  clear.addEventListener("click", () => setScope(null));
  document.addEventListener("map-rows", (event) => {
    document.querySelector("#assets .filter-panel").prepend(scopeBar);
    setScope(event.detail);
    document.getElementById("assets").scrollIntoView();
  });
  paint();
})();
"""
