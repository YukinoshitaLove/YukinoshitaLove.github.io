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

// The dated, server-rendered snapshot remains readable offline and without JavaScript.
async function refreshCitations(section) {
  const response = await fetch(section.dataset.citationsUrl, { credentials: "omit" });
  if (!response.ok) return;
  const stats = await response.json();
  const isCount = value => Number.isSafeInteger(value) && value >= 0;
  const stamp = Date.parse(stats.updated);
  if (stats.scholar_id !== section.dataset.scholarId || !isCount(stats.citedby) ||
      !Number.isFinite(stamp) || stamp <= Date.parse(section.dataset.updated)) return;

  const papers = [...section.querySelectorAll("[data-paper-id]")];
  const counts = papers.map(el => stats.publications?.[el.dataset.paperId]?.num_citations);
  if (!counts.every((count, i) => isCount(count) || (count === undefined && papers[i].parentElement.hidden))) return;

  const date = new Date(stamp);
  const time = section.querySelector("[data-citation-date]");
  time.dateTime = date.toISOString();
  time.textContent = date.toLocaleDateString("en-GB", {
    day: "2-digit", month: "short", year: "numeric", timeZone: "UTC"
  });
  section.querySelector("[data-citation-total]").textContent = String(stats.citedby);
  papers.forEach((el, index) => {
    if (counts[index] === undefined) return;
    el.textContent = String(counts[index]);
    el.parentElement.hidden = false;
  });
  section.dataset.updated = date.toISOString();
}
const citationSection = document.querySelector("[data-citations-url]");
if (citationSection) refreshCitations(citationSection).catch(() => {
  // Offline readers, blocked requests and invalid snapshots retain the published values.
});
