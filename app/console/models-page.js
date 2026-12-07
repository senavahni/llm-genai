// Halaman "Tambah model" (MIG-02): model lokal di disk, preset provider, discovery & impor.
// Semua aksi lewat Admin API: /admin/local-models, /admin/provider-presets, /admin/providers/*.
'use strict';

const ModelsPage = (() => {
  const { h, api, toast, form, help, badge, table, action } = Kit;
  let discovered = null; // { code, items } hasil "Cari model" terakhir

  const btnSm = (variant) => ({ class: `btn btn-${variant} btn-sm` });
  const tasksText = (tasks) => (tasks && tasks.length ? tasks.join(' · ') : '—');
  const warn = (warnings) => (warnings || []).forEach((w) => toast(w, 'err'));

  // ------------------------------------------------------------ lokal
  function localState(m) {
    if (m.registered_as) return badge('active', `Terdaftar: ${m.registered_as}`);
    if (m.format === 'unknown') return badge('archived', 'Tidak didukung');
    if (m.needs_conversion) return badge('missing', 'Perlu konversi');
    return badge('not_needed', 'Baru');
  }

  async function registerLocal(m, refresh) {
    const agentic = (m.tasks || []).includes('tools');
    const v = await form({
      title: `Daftarkan ${m.name}`,
      intro: `Terdeteksi: ${m.model_type} · ${m.runtime_backend} · ${tasksText(m.tasks)}. Field kosong = hasil deteksi.`,
      fields: [
        { name: 'alias', label: 'Alias', value: m.suggested_alias, required: true, help: 'Nama model yang dipakai aplikasi, mis. local/qwen3-4b.' },
        { name: 'device', label: 'Device', type: 'select', value: 'gpu', options: [{ value: 'gpu', label: 'GPU' }, { value: 'npu', label: 'NPU' }] },
        { name: 'is_enabled', label: 'Langsung aktif', type: 'checkbox', value: false, help: 'Default nonaktif: cek dulu budget VRAM & whitelist RUNTIME_ALLOWED_MODELS.' },
        agentic ? { name: 'no_tools', label: 'Matikan tools (bukan agentic)', type: 'checkbox', value: false } : null,
      ].filter(Boolean),
      submitLabel: 'Daftarkan',
    });
    if (!v) return;
    const body = { source: m.path, alias: v.alias, device: v.device, is_enabled: v.is_enabled };
    if (v.no_tools) body.supports_tools = false;
    const r = await api('POST', '/admin/local-models/register', body);
    toast(`${r.alias} terdaftar (${r.is_enabled ? 'aktif' : 'nonaktif'})`);
    warn(r.warnings);
    refresh();
  }

  function localSection(items, refresh) {
    const rowAction = (m) => {
      if (m.registered_as || m.format === 'unknown') return null;
      if (m.needs_conversion) return h('code', { class: 'sub', text: `manage.py add-local "${m.path}" --convert` });
      return action('Daftarkan', () => registerLocal(m, refresh), 'primary', btnSm('primary'));
    };
    return h(
      'section',
      { class: 'card' },
      h('div', { class: 'card-head' }, h('h2', { text: 'Model lokal di disk' }), h('span', { class: 'sub', text: 'local_models/ & cache Hugging Face. Format IR OpenVINO langsung dipakai; safetensors perlu konversi (CLI).' })),
      table(
        [
          { label: 'Artefak', render: (m) => h('div', {}, h('strong', { text: m.name }), h('span', { class: 'sub', text: m.path })) },
          { label: 'Format', render: (m) => h('code', { text: m.format }) },
          { label: 'Tugas', render: (m) => tasksText(m.tasks) },
          { label: 'Status', render: localState },
          { label: 'Aksi', class: 'actions', render: rowAction },
        ],
        items,
        { empty: 'Tidak ada artefak model di local_models/ atau cache Hugging Face.' },
      ),
    );
  }

  // ------------------------------------------------------- preset provider
  async function addProvider(p, refresh) {
    const v = await form({
      title: `Tambah provider ${p.display_name}`,
      intro: p.note || 'API key TIDAK diisi di sini: isi nilainya di .env Gateway pada variabel di bawah.',
      fields: [
        { name: 'code', label: 'Kode', value: p.code, required: true, help: 'Prefix alias model, mis. deepseek/deepseek-chat.' },
        { name: 'display_name', label: 'Nama tampilan', value: p.display_name, required: true },
        { name: 'base_url', label: 'Base URL', value: p.base_url || '', required: p.requires_base_url, placeholder: 'http://10.0.0.5:8000/v1' },
        { name: 'api_key_env', label: 'Variabel .env API key', value: p.api_key_env || '', help: 'Pola NAMA_API_KEY. Kosongkan untuk server tanpa key (LAN).' },
      ],
      submitLabel: 'Tambah',
    });
    if (!v) return;
    const config = { ...p.config };
    if (!v.api_key_env) config.auth = 'none';
    const r = await api('POST', '/admin/providers', {
      code: v.code, display_name: v.display_name, adapter: p.adapter,
      base_url: v.base_url || null, api_key_env: v.api_key_env || null, config,
    });
    toast(`Provider ${r.code} ditambahkan${r.api_key_env ? ` — isi ${r.api_key_env} di .env lalu restart Gateway` : ''}`);
    refresh();
  }

  function presetSection(presets, providers, refresh) {
    const existing = new Set(providers.map((p) => p.code));
    return h(
      'section',
      { class: 'card' },
      h('div', { class: 'card-head' }, h('h2', { text: 'Provider remote (preset)' }), h('span', { class: 'sub', text: 'Format API OpenAI/Anthropic-compatible; adapter sudah ada, tinggal isi alamat & variabel key.' })),
      table(
        [
          { label: 'Preset', render: (p) => h('div', {}, h('strong', { text: p.display_name }), h('span', { class: 'sub', text: `${p.code} · adapter ${p.adapter}` })) },
          { label: 'Base URL', render: (p) => (p.base_url ? h('code', { text: p.base_url }) : h('span', { class: 'sub', text: 'diisi saat tambah' })) },
          { label: 'Variabel .env', render: (p) => (p.api_key_env ? h('code', { text: p.api_key_env }) : '—') },
          { label: 'Aksi', class: 'actions', render: (p) => (existing.has(p.code) ? badge('active', 'Sudah ada') : action('Tambah', () => addProvider(p, refresh), 'ghost', btnSm('ghost'))) },
        ],
        presets,
      ),
    );
  }

  // ------------------------------------------------------ discovery & impor
  async function discover(code, refresh) {
    const r = await api('GET', `/admin/providers/${encodeURIComponent(code)}/discover`);
    discovered = { code, items: r.data };
    refresh();
  }

  async function importModels(refresh) {
    const fresh = discovered.items.filter((m) => !m.registered_as && m.model_type);
    const items = fresh.map((m) => ({ value: m.id, label: m.id, group: m.model_type, sub: tasksOf(m), search: m.display_name || '' }));
    const v = await form({
      title: `Impor model ${discovered.code}`,
      intro: 'Model diimpor NONAKTIF secara default. Cek harga & kapabilitas, lalu aktifkan di halaman Provider.',
      fields: [
        { name: 'ids', label: 'Model', type: 'picker', multiple: true, items, value: [], help: 'Kosongkan dan isi pola di bawah untuk impor banyak sekaligus.' },
        { name: 'pattern', label: 'Atau pola (glob)', placeholder: 'deepseek-*', help: 'Pisahkan dengan koma. * = semua (maks. 200).' },
        { name: 'tier', label: 'Tier', type: 'select', value: 'light', options: [{ value: 'light', label: 'light' }, { value: 'heavy', label: 'heavy' }] },
        { name: 'is_enabled', label: 'Langsung aktif', type: 'checkbox', value: false },
      ],
      submitLabel: 'Impor',
    });
    if (!v) return;
    const match = v.ids.length ? v.ids : v.pattern.split(',').map((s) => s.trim()).filter(Boolean);
    if (!match.length) return toast('Pilih model atau isi pola', 'err');
    const r = await api('POST', `/admin/providers/${encodeURIComponent(discovered.code)}/import`, { match, tier: v.tier, is_enabled: v.is_enabled });
    toast(`${r.imported.length} model diimpor, ${r.skipped.length} dilewati`);
    warn(r.warnings);
    await discover(discovered.code, refresh);
  }

  function tasksOf(m) {
    const caps = [['tools', m.supports_tools], ['vision', m.supports_vision], ['json', m.supports_json_mode]];
    return [m.model_type || 'dilewati', ...caps.filter(([, on]) => on).map(([k]) => k)].join(' · ');
  }

  function discoverSection(providers, refresh) {
    const remote = providers.filter((p) => p.kind === 'remote' && p.is_enabled);
    if (discovered && !remote.some((p) => p.code === discovered.code)) discovered = null;
    const result = discovered
      ? h('div', { class: 'stack' },
          h('div', { class: 'card-head' }, h('h2', { text: `${discovered.items.length} model di ${discovered.code}` }),
            action('Impor…', () => importModels(refresh), 'primary', btnSm('primary'))),
          table(
            [
              { label: 'Model upstream', render: (m) => h('div', {}, h('code', { text: m.id }), m.display_name ? h('span', { class: 'sub', text: m.display_name }) : null) },
              { label: 'Tugas', render: tasksOf },
              { label: 'Konteks', class: 'num', render: (m) => (m.context_window ? m.context_window.toLocaleString('id-ID') : '—') },
              { label: 'Status', render: (m) => (m.registered_as ? badge('active', m.registered_as) : badge('not_needed', m.alias)) },
            ],
            discovered.items,
          ),
          h('p', { class: 'muted', text: 'Kapabilitas yang tidak dilaporkan provider ditandai tidak ada; ubah setelah impor (PATCH /admin/models).' }))
      : null;
    return h(
      'section',
      { class: 'card' },
      h('div', { class: 'card-head' }, h('h2', { text: 'Impor model dari provider' }), h('span', { class: 'sub', text: 'Ambil daftar model dari API provider (GET /models) lalu pilih yang diimpor.' })),
      h('div', { class: 'actions' }, remote.map((p) => action(`Cari model ${p.code}`, () => discover(p.code, refresh), discovered && discovered.code === p.code ? 'primary' : 'ghost', btnSm(discovered && discovered.code === p.code ? 'primary' : 'ghost')))),
      remote.length ? null : h('p', { class: 'muted', text: 'Belum ada provider remote aktif. Tambahkan dari preset di atas dan isi key-nya di .env.' }),
      result,
    );
  }

  async function render({ refresh }, pageHead) {
    const [local, presets, providers] = await Promise.all([
      api('GET', '/admin/local-models'),
      api('GET', '/admin/provider-presets'),
      api('GET', '/admin/providers'),
    ]);
    return h(
      'div',
      { class: 'stack' },
      pageHead('04 · Tambah model', 'Model lokal & provider', 'Daftarkan model yang sudah ada di disk, tambah provider dari preset, lalu impor model dari API provider.'),
      localSection(local.data, refresh),
      presetSection(presets.data, providers.data, refresh),
      discoverSection(providers.data, refresh),
      help('Lewat command line', [
        h('p', {}, h('code', { text: 'python scripts\\manage.py scan-local' }), ' · ', h('code', { text: 'add-local <path|org/repo> [--convert]' })),
        h('p', {}, h('code', { text: 'python scripts\\manage.py add-provider deepseek' }), ' · ', h('code', { text: 'discover-models deepseek' }), ' · ', h('code', { text: 'import-models deepseek --match "deepseek-*"' })),
      ]),
    );
  }

  return { render };
})();
