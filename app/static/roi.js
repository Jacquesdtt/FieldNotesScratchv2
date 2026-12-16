// Time payback is independent of the hourly rate, even when time has no cash value.
export function calculateROI({ minutes, runs, users, rate, build, monthly }) {
  const inputs = [minutes, runs, users, rate, build, monthly];
  if (!inputs.every(n => Number.isFinite(n) && n >= 0) ||
      !Number.isSafeInteger(users) || users < 1) return null;

  const gross = minutes * runs * users * 48 / 60;
  const maintenance = monthly * 12;
  // Avoid spurious tiny gains at break-even due to binary floating-point arithmetic.
  const difference = (a, b) => Math.abs(a - b) <= Number.EPSILON * 4 * Math.max(a, b) ? 0 : a - b;
  const net = difference(gross, maintenance);
  const value = difference(net, build) * rate;
  const payback = net > 0 ? build * 12 / net : null;
  if (![gross, net, value, payback ?? 0].every(Number.isFinite)) return null;
  return { gross, net, value, payback };
}
