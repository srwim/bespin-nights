// Fills in the status line from the status.json next to the page.
async function refresh() {

  const accounts = document.getElementById('accounts');
  const characters = document.getElementById('characters');
  const n = v => Number(v).toLocaleString('en-US');
  const meta = document.getElementById('meta');
  const dot = document.getElementById('dot');
  try {
    const r = await fetch('status.json', { cache: 'no-store' });
    if (!r.ok) throw new Error(r.status);
    const s = await r.json();
    dot.classList.remove("down");
    const time = new Date(s.updated).toLocaleTimeString([], { hour: 'numeric', minute: '2-digit', timeZoneName: 'short' });
    accounts.textContent = n(s.accounts);
    characters.textContent = n(s.characters);
    meta.textContent = `24hr peak: ${n(s.peakAccounts)} accounts · ${n(s.peak)} characters · updated ${time}`;
  } catch {
    accounts.textContent = characters.textContent = '—';
    dot.classList.add('down');
    meta.textContent = 'Sample feed unavailable';
  }
}
refresh();
setInterval(refresh, 60000);
