// Keep the section marker in sync even when an external link opens an older bookmark.
const navLinks = [...document.querySelectorAll(".site-nav a[href^='#']")];
const sectionLinks = navLinks.map(link => ({ link, section: document.querySelector(link.hash) }))
  .filter(entry => entry.section);
const header = document.querySelector(".site-header");
let pendingFrame = false;
function markCurrentSection() {
  const headerBottom = header.getBoundingClientRect().bottom + 30;
  let active = sectionLinks[0];
  for (const entry of sectionLinks) {
    if (entry.section.getBoundingClientRect().top <= headerBottom) active = entry;
  }
  for (const entry of sectionLinks) {
    if (entry === active) entry.link.setAttribute("aria-current", "location");
    else entry.link.removeAttribute("aria-current");
  }
  pendingFrame = false;
}
function scheduleSectionUpdate() {
  if (!pendingFrame) {
    pendingFrame = true;
    requestAnimationFrame(markCurrentSection);
  }
}
if (header && sectionLinks.length) {
  markCurrentSection();
  window.addEventListener("scroll", scheduleSectionUpdate, { passive: true });
  window.addEventListener("resize", scheduleSectionUpdate);
}

// Keep the dated, server-rendered Scholar snapshot until a complete, newer one arrives.
const isCount = value => Number.isSafeInteger(value) && value >= 0;

function applyScholar(stats, panel) {
  if (stats.scholar_id !== panel.dataset.scholarId || !isCount(stats.citedby)) return false;
  const links = [...document.querySelectorAll("[data-scholar-paper]")];
  const counts = links.map(link => stats.publications?.[link.dataset.scholarPaper]?.num_citations);
  if (!counts.every((count, i) => isCount(count) || (count === undefined && links[i].hidden))) return false;
  links.forEach((link, index) => {
    if (counts[index] === undefined) return;
    link.querySelector("span").textContent = String(counts[index]);
    link.hidden = false;
  });
  panel.querySelector("[data-total]").textContent = String(stats.citedby);
  return true;
}

async function refreshScholar(panel) {
  if (!panel) return;
  try {
    const response = await fetch(panel.dataset.url, { credentials: "omit" });
    if (!response.ok) return;
    const stats = await response.json();
    const stamp = Date.parse(stats.updated);
    if (!Number.isFinite(stamp) || stamp <= Date.parse(panel.dataset.updated) || !applyScholar(stats, panel)) return;
    const date = new Date(stamp);
    const time = panel.querySelector("time");
    time.dateTime = date.toISOString();
    time.textContent = date.toLocaleDateString("en-GB", {
      day: "2-digit", month: "short", year: "numeric", timeZone: "UTC"
    });
    panel.dataset.updated = time.dateTime;
  } catch {
    // A network failure or malformed response leaves the published snapshot in view.
  }
}

refreshScholar(document.getElementById("scholar-stats"));
