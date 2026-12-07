// Halaman "Model lokal": nyalakan/matikan model di Local Runtime (GPU/NPU).
// Default RUNTIME_AUTOLOAD=false: setiap start semua model mati; compile hanya saat "Nyalakan".
'use strict';

const RuntimePage = (() => {
  const { h, api, toast, confirm, help, badge, table, action } = Kit;
  const btnSm = (variant) => ({ class: `btn btn-${variant} btn-sm` });

  // model DB lokal + status runtime → satu baris per model
  function rows(models, rt) {
    const loaded = {};
    for (const [device, d] of Object.entries(rt ? rt.devices : {})) {
      for (const m of d.models) loaded[m.alias] = { ...m, device };
    }
    const inCatalog = new Set(rt ? rt.catalog : []);
    const rejected = new Set(rt ? rt.rejected_not_whitelisted : []);
    return models.map((m) => {
      let state = 'off';
      if (!m.is_enabled) state = 'disabled';
      else if (loaded[m.alias]) state = 'on';
      else if (rejected.has(m.alias)) state = 'whitelist';
      else if (rt && !inCatalog.has(m.upstream_name)) state = 'unknown';
      return { ...m, state, live: loaded[m.alias] || null };
    });
  }

  const STATE = {
    on: ['active', 'Menyala'],
    off: ['not_needed', 'Mati'],
    disabled: ['archived', 'Nonaktif di katalog'],
    whitelist: ['missing', 'Di luar whitelist'],
    unknown: ['missing', 'Belum dibaca runtime'],
  };

  async function turnOn(m, refresh) {
    toast(`Menyalakan ${m.alias}… compile pertama bisa beberapa menit`);
    const r = await api('POST', `/admin/runtime/models/${m.alias}/load`);
    toast(`${r.model} menyala (${(r.load_ms / 1000).toFixed(1)} detik)`);
    refresh();
  }

  async function turnOff(m, refresh) {
    const busy = m.live.in_flight ? ` Sedang melayani ${m.live.in_flight} request (ditunggu maks. 60 detik).` : '';
    const ok = await confirm({ title: `Matikan ${m.alias}?`, message: `Memori ${m.live.device.toUpperCase()} dibebaskan. Request berikutnya ke model ini ditolak dan route memakai kandidat lain.${busy}`, confirmLabel: 'Matikan', danger: true });
    if (!ok) return;
    await api('POST', `/admin/runtime/models/${m.alias}/unload?force=true`);
    toast(`${m.alias} dimatikan`);
    refresh();
  }

  function rowAction(m, refresh) {
    if (m.state === 'on') return action('Matikan', () => turnOff(m, refresh), 'danger', btnSm('danger'));
    if (m.state === 'off') return action('Nyalakan', () => turnOn(m, refresh), 'primary', btnSm('primary'));
    if (m.state === 'disabled') return h('span', { class: 'sub', text: 'aktifkan dulu di menu Provider' });
    if (m.state === 'whitelist') return h('span', { class: 'sub', text: 'tambahkan ke RUNTIME_ALLOWED_MODELS' });
    return h('span', { class: 'sub', text: 'muat ulang katalog runtime' });
  }

  function devicesCard(rt) {
    return h(
      'section',
      { class: 'card' },
      h('div', { class: 'card-head' }, h('h2', { text: 'Memori device' }), h('span', { class: 'sub', text: rt.autoload ? 'RUNTIME_AUTOLOAD=true: model dimuat otomatis saat request' : 'Mode manual: model hanya menyala lewat tombol Nyalakan' })),
      table(
        [
          { label: 'Device', render: (d) => h('div', {}, h('strong', { text: d.device.toUpperCase() }), h('span', { class: 'sub', text: d.name || '' })) },
          { label: 'Terpakai', class: 'num', render: (d) => `${d.used_mb.toLocaleString('id-ID')} / ${d.budget_mb.toLocaleString('id-ID')} MB` },
          { label: 'Status', render: (d) => (d.loading ? badge('missing', 'Memuat…') : badge(d.available ? 'active' : 'archived', d.available ? 'Siap' : 'Tidak terdeteksi')) },
        ],
        Object.entries(rt.devices).map(([device, d]) => ({ ...d, device })),
      ),
    );
  }

  async function render({ refresh }, pageHead) {
    const models = (await api('GET', '/admin/models')).data.filter((m) => m.device !== 'remote');
    let rt = null;
    let rtError = null;
    try {
      rt = await api('GET', '/admin/runtime/status');
    } catch (e) {
      rtError = e.message || 'Runtime tidak terjangkau';
    }
    const list = rows(models, rt);
    return h(
      'div',
      { class: 'stack' },
      pageHead('05 · Model lokal', 'Nyalakan & matikan model lokal', 'Saat Gateway start, semua model lokal mati (tidak ada compile). Nyalakan model yang dibutuhkan; route yang memuat model mati otomatis memakai kandidat berikutnya.', [action('Muat ulang', refresh, 'ghost')]),
      rtError ? h('section', { class: 'card' }, h('p', { class: 'form-error', text: `Local Runtime tidak terjangkau: ${rtError}. Jalankan start.bat tanpa --no-runtime.` })) : devicesCard(rt),
      h(
        'section',
        { class: 'card' },
        table(
          [
            { label: 'Model', render: (m) => h('div', {}, h('code', { text: m.alias }), h('span', { class: 'sub', text: `${m.device.toUpperCase()} · ${m.tasks.join(' · ')}` })) },
            { label: 'VRAM', class: 'num', render: (m) => (m.vram_mb ? `${m.vram_mb.toLocaleString('id-ID')} MB` : '—') },
            { label: 'Status', render: (m) => badge(STATE[m.state][0], STATE[m.state][1]) },
            { label: 'Aktivitas', render: (m) => (m.live ? `${m.live.in_flight} request · idle ${m.live.idle_s} s` : '—') },
            { label: 'Aksi', class: 'actions', render: (m) => (rt ? rowAction(m, refresh) : null) },
          ],
          list,
          { empty: 'Belum ada model lokal di katalog. Tambahkan lewat menu Tambah model.' },
        ),
      ),
      help('Catatan', [
        'Menyalakan model baru bisa mematikan model lain di device yang sama bila memori tidak cukup (yang paling lama tidak dipakai).',
        'Restart Gateway mematikan semua model. Untuk perilaku lama (warmup otomatis), set RUNTIME_AUTOLOAD=true di .env.',
      ]),
    );
  }

  return { render };
})();
