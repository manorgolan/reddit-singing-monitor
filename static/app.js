// ── State ──
let posts = [];
let statusData = {};
let statusInterval = null;

// ── Boot ──
document.addEventListener("DOMContentLoaded", () => {
  fetchPosts().then(() => populateKeywordFilter());
  fetchStatus();
  statusInterval = setInterval(fetchStatus, 10000);

  document.getElementById("btn-scan").addEventListener("click", triggerScan);
  document.getElementById("filter-status").addEventListener("change", renderTable);
  document.getElementById("filter-keyword").addEventListener("change", renderTable);

  // Event delegation for Skip buttons
  document.getElementById("posts-body").addEventListener("click", (e) => {
    const row = e.target.closest("tr");
    const id = row?.dataset.postId;
    if (!id) return;
    if (e.target.matches(".btn-skip")) skipPost(id);
  });
});

// ── API calls ──
async function fetchPosts() {
  try {
    const res = await fetch("/api/posts");
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    posts = await res.json();
  } catch (e) {
    console.error("fetchPosts failed:", e);
  }
  renderTable();
}

async function fetchStatus() {
  try {
    const res = await fetch("/api/status");
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    statusData = await res.json();
  } catch (e) {
    console.error("fetchStatus failed:", e);
  }
  updateTopBar();
}

function populateKeywordFilter() {
  const keywords = [...new Set(posts.map(p => p.keyword_matched).filter(Boolean))];
  const sel = document.getElementById("filter-keyword");
  while (sel.options.length > 1) sel.remove(1);
  keywords.forEach(kw => {
    const opt = document.createElement("option");
    opt.value = kw;
    opt.textContent = kw;
    sel.appendChild(opt);
  });
}

async function triggerScan() {
  const btn = document.getElementById("btn-scan");
  btn.disabled = true;
  btn.textContent = "Scanning...";
  try {
    await fetch("/api/scan", { method: "POST" });
  } catch (e) {
    console.error("triggerScan failed:", e);
    btn.disabled = false;
    btn.textContent = "Scan Now";
    return;
  }

  let pollCount = 0;
  const MAX_POLLS = 150; // 5 minutes
  const poll = setInterval(async () => {
    try {
      pollCount++;
      if (pollCount > MAX_POLLS) {
        clearInterval(poll);
        btn.disabled = false;
        btn.textContent = "Scan Now";
        return;
      }
      const res = await fetch("/api/status");
      if (!res.ok) return;
      const s = await res.json();
      if (!s.is_scanning) {
        clearInterval(poll);
        btn.disabled = false;
        btn.textContent = "Scan Now";
        await fetchPosts();
        populateKeywordFilter();
      }
    } catch (e) {
      console.error("Poll error:", e);
    }
  }, 2000);
}

async function skipPost(id) {
  try {
    const res = await fetch(`/api/posts/${id}/skip`, { method: "POST" });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const updated = await res.json();
    const idx = posts.findIndex(p => p.id === updated.id);
    if (idx !== -1) posts[idx] = updated;
    renderTable();
  } catch (e) {
    console.error("skipPost failed:", e);
  }
}

// ── UI ──
function updateTopBar() {
  const el = document.getElementById("scan-status");
  if (statusData.is_scanning) {
    el.textContent = "Scanning...";
  } else if (statusData.last_scanned_at) {
    const raw = statusData.last_scanned_at;
    const d = new Date(raw.endsWith("Z") || raw.includes("+") ? raw : raw + "Z");
    el.textContent = `Last scanned: ${d.toLocaleTimeString()}`;
  } else {
    el.textContent = "Idle";
  }
}

function renderTable() {
  const statusFilter = document.getElementById("filter-status").value;
  const keywordFilter = document.getElementById("filter-keyword").value;

  let filtered = posts;
  if (statusFilter) filtered = filtered.filter(p => p.status === statusFilter);
  if (keywordFilter) filtered = filtered.filter(p => p.keyword_matched === keywordFilter);

  const tbody = document.getElementById("posts-body");
  const emptyState = document.getElementById("empty-state");
  const table = document.getElementById("posts-table");

  if (filtered.length === 0) {
    table.style.display = "none";
    emptyState.style.display = "block";
    return;
  }
  table.style.display = "table";
  emptyState.style.display = "none";
  tbody.innerHTML = filtered.map(renderRow).join("");
}

function renderRow(p) {
  const subs = formatSubscribers(p.subreddit_subscribers);
  const timeAgo = p.created_utc ? formatTimeAgo(p.created_utc) : "?";
  const badge = `<span class="badge badge-${p.status}">${p.status}</span>`;

  return `<tr data-post-id="${p.id}">
    <td class="subreddit">${escHtml(p.subreddit)}</td>
    <td class="subscribers">${subs}</td>
    <td class="title"><a href="${safeUrl(p.url)}" target="_blank" rel="noopener">${escHtml(p.title)}</a></td>
    <td class="author">u/${escHtml(p.author || "?")}</td>
    <td class="posted-time">${timeAgo}</td>
    <td class="keyword"><span>${escHtml(p.keyword_matched)}</span></td>
    <td>${badge}</td>
    <td><button class="btn-skip" ${p.status !== "new" ? "disabled" : ""}>Skip</button></td>
  </tr>`;
}

function formatSubscribers(n) {
  if (!n) return "?";
  if (n >= 1000000) return (n / 1000000).toFixed(1) + "M";
  if (n >= 1000) return (n / 1000).toFixed(0) + "k";
  return n.toString();
}

function formatTimeAgo(isoStr) {
  const normalized = isoStr.endsWith("Z") || isoStr.includes("+") ? isoStr : isoStr + "Z";
  const d = new Date(normalized);
  const diffMs = Date.now() - d.getTime();
  const mins = Math.floor(diffMs / 60000);
  if (mins < 60) return `${mins}m ago`;
  const hrs = Math.floor(mins / 60);
  if (hrs < 24) return `${hrs}h ago`;
  return `${Math.floor(hrs / 24)}d ago`;
}

function escHtml(str) {
  if (!str) return "";
  return str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
}

function safeUrl(url) {
  if (!url) return "#";
  try {
    const parsed = new URL(url);
    return (parsed.protocol === "https:" || parsed.protocol === "http:") ? url : "#";
  } catch { return "#"; }
}
