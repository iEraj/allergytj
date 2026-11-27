// Shared guard for scheduled endpoints. Files prefixed with "_" in api/ are not
// deployed as routes. Vercel Cron sends "Authorization: Bearer <CRON_SECRET>" when the
// CRON_SECRET environment variable is set; anything without it is refused, so the
// public cannot trigger posts or builds. Fails closed if the secret is not configured.
import { timingSafeEqual } from 'node:crypto';

export function isAuthorizedCron(req) {
  var secret = process.env.CRON_SECRET;
  if (!secret) return false;
  var given = Buffer.from(String(req.headers.authorization || ''));
  var expected = Buffer.from('Bearer ' + secret);
  return given.length === expected.length && timingSafeEqual(given, expected);
}
