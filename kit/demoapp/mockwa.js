// Mock OpenWA for filming: new sessions show a QR, become "ready" a few seconds after the QR is first shown,
// then serve the built-in demo chats.
const express = require((process.env.DASH||'/home/claude/whatseaze-dashboard')+'/node_modules/express');
const demo = require((process.env.DASH||'/home/claude/whatseaze-dashboard')+'/lib/demowa');
const QR = require('fs').readFileSync('/tmp/qr.txt', 'utf8');
const S = new Map(); let n = 0;
const app = express(); app.use(express.json({ limit: '30mb' }));
const READY_AFTER = +process.env.READY_AFTER || 9000;
const st = (id) => { const s = S.get(id) || { id, qrAt: 0 }; S.set(id, s); if (s.qrAt && Date.now() - s.qrAt > READY_AFTER) s.ready = true; return s; };
app.post('/mock/reset', (req, res) => { S.clear(); res.json({ ok: true }); });
app.post('/api/sessions', (req, res) => { const id = 'mock' + (++n) + Date.now().toString(36); S.set(id, { id, qrAt: 0 }); res.json({ id, name: req.body.name, status: 'created' }); });
app.all('/api/sessions/:id*', (req, res) => {
  const id = req.params.id, rest = (req.params[0] || '').replace(/^\//, '');
  const s = st(id);
  if (!rest && req.method === 'GET') return res.json(s.ready ? { id, status: 'ready', phone: '971500000009', phoneNumber: '971500000009', pushName: 'Sales' } : { id, status: s.qrAt ? 'qr_ready' : 'initializing' });
  if (rest === 'qr') { if (!s.qrAt) s.qrAt = Date.now(); return res.json(s.ready ? { status: 'ready' } : { qrCode: QR, status: 'qr_ready' }); }
  if (rest === 'start' || rest === 'logout') return res.json({ id, status: s.ready ? 'ready' : 'initializing' });
  if (!s.ready) return res.json([]);
  Promise.resolve(demo.call(req.method, req.originalUrl.replace(/^\/api/, ''), req.body)).then((r) => res.json(r)).catch((e) => res.status(400).json({ message: e.message }));
});
app.all('/api/*', (req, res) => res.json([]));
app.listen(5701, () => console.log('mockwa up'));
