/* Read-only OKKI tag-list snapshot. Paste as one browser evaluation; do not click rows. */
(async () => {
  const ROW = ".mail-list-item-wrapper";
  const FIELD = {
    mail_id: 'a[href*="mail_id="]',
    subject: ".subject",
    display_time: ".time, .mail-time, [data-field='time']",
    sender: ".sender, .from, [data-field='sender']",
    customer_email: "[data-email], .email, [data-field='email']",
  };
  const capturedAt = new Date().toISOString();
  const byId = new Map();
  const stableOrder = [];
  const initialRows = document.querySelectorAll(ROW);
  if (initialRows.length === 0) {
    throw new Error("SNAPSHOT_ROW_SELECTOR_UNKNOWN:SNAPSHOT_EMPTY_LIST");
  }
  let unchangedPasses = 0;
  let previousSize = -1;
  for (let pass = 0; pass < 200 && unchangedPasses < 3; pass += 1) {
    for (const row of document.querySelectorAll(ROW)) {
      const href = row.querySelector(FIELD.mail_id)?.getAttribute("href") || "";
      const mailId = new URL(href, location.href).searchParams.get("mail_id") || row.dataset.mailId || "";
      const read = (selector) => (row.querySelector(selector)?.textContent || "").trim();
      const emailNode = row.querySelector(FIELD.customer_email);
      const record = {
        mail_id: mailId.trim(),
        subject: read(FIELD.subject),
        display_time: read(FIELD.display_time),
        sender: read(FIELD.sender),
        customer_email: ((emailNode?.dataset.email || emailNode?.textContent) || "").trim(),
      };
      const missing = Object.entries(record).filter(([, value]) => !value).map(([key]) => key);
      if (missing.length) throw new Error(`SNAPSHOT_MISSING_FIELD:${mailId || "unknown"}:${missing.join(",")}`);
      if (byId.has(mailId) && JSON.stringify(byId.get(mailId)) !== JSON.stringify(record)) {
        throw new Error(`SNAPSHOT_DUPLICATE_CONFLICT:${mailId}`);
      }
      if (!byId.has(mailId)) stableOrder.push(mailId);
      byId.set(mailId, record);
    }
    unchangedPasses = byId.size === previousSize ? unchangedPasses + 1 : 0;
    previousSize = byId.size;
    const scroller = document.querySelector(".mail-list, .mail-list-wrapper, [class*='mail-list']");
    if (!scroller) throw new Error("SNAPSHOT_SCROLL_CONTAINER_MISSING");
    scroller.scrollTop = scroller.scrollHeight;
    await new Promise((resolve) => setTimeout(resolve, 500));
  }
  if (unchangedPasses < 3) throw new Error("SNAPSHOT_SCROLL_DID_NOT_CONVERGE");
  if (stableOrder.length === 0) throw new Error("SNAPSHOT_EMPTY_LIST");
  const items = stableOrder.map((mailId, index) => ({list_index: index + 1, ...byId.get(mailId), captured_at: capturedAt}));
  const snapshot = {schema_version: 1, captured_at: capturedAt, sort: "stable first-observed DOM order", items};
  const storageKey = `agico-inquiry-snapshot:${capturedAt}`;
  const serialized = JSON.stringify(snapshot);
  try {
    localStorage.setItem(storageKey, serialized);
    if (localStorage.getItem(storageKey) !== serialized) {
      throw new Error("read-back mismatch");
    }
  } catch (error) {
    throw new Error(`SNAPSHOT_PERSISTENCE_VERIFY_FAILED:${error.message}`);
  }
  return snapshot;
})()
