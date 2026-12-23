// Draws the last year of GitHub contributions as a 3D skyline (animated SVG, no dependencies).
// Run by .github/workflows/skyline.yml. Local preview: node scripts/skyline.mjs --empty
import { readFileSync, writeFileSync } from 'node:fs';

const OUT = new URL('../assets/profile/', import.meta.url);
const glyphs = JSON.parse(readFileSync(new URL('./glyphs.json', import.meta.url)));
const C = { sky: '#1550a8', deep: '#0b2f6b', white: '#ffffff', shade: '#8fb1e3', pale: '#cfe0fa', brass: '#ffb930', brassD: '#c97a0a', floor: '#0f418c' };
const f = (v) => String(Math.round(v * 10) / 10);

const width = (s, size, w) => [...s].reduce((a, c) => a + (glyphs[w][c] ?? glyphs[w][' '])[0], 0) * size / 1000;
function text(s, x, y, size, fill, w = 'body', end = false) {
  let at = end ? x - width(s, size, w) : x;
  return [...s].map((c) => {
    const [adv, d] = glyphs[w][c] ?? glyphs[w][' '];
    const o = d ? `<path fill="${fill}" transform="translate(${f(at)} ${y}) scale(${size / 1000})" d="${d}"/>` : '';
    at += adv * size / 1000;
    return o;
  }).join('');
}

async function calendar() {
  const user = process.env.GITHUB_REPOSITORY_OWNER, token = process.env.GITHUB_TOKEN;
  if (!user || !token) throw new Error('GITHUB_REPOSITORY_OWNER and GITHUB_TOKEN are required');
  const res = await fetch('https://api.github.com/graphql', {
    method: 'POST', headers: { Authorization: `bearer ${token}`, 'User-Agent': user },
    body: JSON.stringify({ query: 'query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount weekday}}}}}}', variables: { u: user } }),
  });
  const json = await res.json();
  const cal = json.data?.user?.contributionsCollection?.contributionCalendar;
  if (!cal) throw new Error('GitHub API: ' + JSON.stringify(json.errors ?? json));
  return { total: cal.totalContributions, weeks: cal.weeks.map((w) => w.contributionDays.map((d) => [d.weekday, d.contributionCount])) };
}

const empty = process.argv.includes('--empty');
const mock = process.argv.includes('--mock'); // layout test only, never committed
const data = empty || mock
  ? { total: 0, weeks: Array.from({ length: 53 }, () => Array.from({ length: 7 }, (_, d) => [d, mock ? Math.max(0, Math.round(Math.random() ** 3 * 18 - 1)) : 0])) }
  : await calendar();
const days = data.weeks.flat().map((d) => d[1]);
if (mock) data.total = days.reduce((a, b) => a + b, 0);
let run = 0, best = 0;
for (const n of days) { run = n ? run + 1 : 0; best = Math.max(best, run); }
const max = Math.max(1, ...days);

const W = 1000, H = 430, S = 16.6, T = 20 * Math.PI / 180, sp = 0.5, cp = 0.866, X0 = 88, Y0 = 118;
const P = (x, y, z) => [X0 + S * (x * Math.cos(T) - z * Math.sin(T)), Y0 + S * sp * (x * Math.sin(T) + z * Math.cos(T)) - y * cp];
const pts = (a) => a.map((p) => { const [x, y] = P(...p); return f(x) + ',' + f(y); }).join(' ');

let city = '';
data.weeks.forEach((week, w) => week.forEach(([d, n]) => {
  const a = w + 0.09, b = w + 0.91, c = d + 0.09, e = d + 0.91;
  if (!n) { city += `<polygon points="${pts([[a, 0, c], [b, 0, c], [b, 0, e], [a, 0, e]])}" fill="${C.floor}"/>`; return; }
  const h = 8 + 92 * Math.log1p(n) / Math.log1p(max), hot = n >= max * 0.6;
  const [top, left, right] = hot ? ['#ffd77d', C.brass, C.brassD] : [C.white, C.pale, C.shade];
  const start = (w * 0.025 + d * 0.03).toFixed(2), total = (+start + 0.7).toFixed(2), k = (start / total).toFixed(3);
  const face = (g, fill) => `<polygon points="${pts(g(h))}" fill="${fill}"><animate attributeName="points" dur="${total}s" fill="freeze" calcMode="spline" keyTimes="0;${k};1" keySplines="0 0 1 1;.2 .8 .3 1" values="${pts(g(0))};${pts(g(0))};${pts(g(h))}"/></polygon>`;
  city += face((y) => [[b, 0, c], [b, 0, e], [b, y, e], [b, y, c]], right)
        + face((y) => [[a, 0, e], [b, 0, e], [b, y, e], [a, y, e]], left)
        + face((y) => [[a, y, c], [b, y, c], [b, y, e], [a, y, e]], top);
}));

const num = (n) => n.toLocaleString('en-US');
const label = empty
  ? text('Skyline is being built', 40, H - 58, 34, C.white, 'bold') + text('The first workflow run draws it from live data.', 40, H - 28, 21, C.pale)
  : text(num(data.total), 40, H - 62, 58, C.white, 'bold') + text('contributions in the last year', 40, H - 30, 21, C.pale)
    + text(num(best) + (best === 1 ? ' day' : ' days'), W - 40, 62, 34, C.white, 'bold', true) + text('longest streak', W - 40, 90, 21, C.pale, 'body', true);
const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img"><title>${empty ? 'Contribution skyline' : `${num(data.total)} contributions in the last year, longest streak ${best} days`}</title><rect width="${W}" height="${H}" rx="20" fill="${C.sky}"/>${city}${label}</svg>`;
const dir = mock ? new URL('../../gen/', import.meta.url) : OUT;
writeFileSync(new URL('skyline.svg', dir), svg);
writeFileSync(new URL('skyline-still.svg', dir), svg.replace(/<animate\b[^>]*\/>/g, ''));
console.log(`skyline: ${data.total} contributions, ${Math.round(svg.length / 1024)} KB`);
