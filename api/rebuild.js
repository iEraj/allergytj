// Daily backstop rebuild (Vercel Cron), so the air quality / weather snapshot that
// build_html.py writes into the static HTML is never more than a day old, even if the
// 3-hourly GitHub Actions schedule is paused.
//
// Environment variables (Vercel project settings, never committed):
//   DEPLOY_HOOK_URL - Vercel Deploy Hook for the production branch
//   CRON_SECRET     - see _cron-auth.js
import { isAuthorizedCron } from './_cron-auth.js';

export default async function handler(req, res) {
  if (!isAuthorizedCron(req)) {
    res.status(401).json({ error: 'Unauthorized' });
    return;
  }
  var hook = process.env.DEPLOY_HOOK_URL;
  if (!hook) {
    res.status(500).json({ error: 'Not configured' });
    return;
  }
  try {
    var r = await fetch(hook, { method: 'POST' });
    if (!r.ok) throw new Error('deploy hook returned HTTP ' + r.status);
    res.status(200).json({ ok: true });
  } catch (e) {
    // Details go to the server log only: error text could contain the hook URL
    console.error('rebuild failed:', e && e.name);
    res.status(502).json({ error: 'Rebuild trigger failed' });
  }
}
