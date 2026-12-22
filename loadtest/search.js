// Replays real queries. Closed loop: MODE=closed VUS=n. Open loop: MODE=open RATE=requests/s.
// The first WARMUP seconds are a separate scenario and are not recorded.
import http from 'k6/http';
import exec from 'k6/execution';
import { Counter, Trend } from 'k6/metrics';
import { SharedArray } from 'k6/data';

const queries = new SharedArray('queries', () => JSON.parse(open(__ENV.QUERIES)));
const warmup = Number(__ENV.WARMUP || 10);
const duration = Number(__ENV.DURATION || 30);
const latency = new Trend('latency', true);
const stages = {};
for (const s of ['bm25', 'encode', 'ann', 'fuse', 'gate', 'rerank', 'total']) stages[s] = new Trend(`stage_${s}`, true);
const ok = new Counter('answered');
const failed = new Counter('failures');
const inWindow = new Counter('answered_in_window');
const reranked = new Counter('reranked');

function load(seconds, start) {
  const common = { startTime: `${start}s`, gracefulStop: '30s' };
  if (__ENV.MODE === 'open') {
    return { ...common, executor: 'constant-arrival-rate', rate: Math.round(Number(__ENV.RATE) * 100), timeUnit: '100s',
      duration: `${seconds}s`, preAllocatedVUs: 100, maxVUs: 400 };
  }
  return { ...common, executor: 'constant-vus', vus: Number(__ENV.VUS), duration: `${seconds}s` };
}

export const options = {
  scenarios: { warmup: load(warmup, 0), main: load(duration, warmup) },
  summaryTrendStats: ['avg', 'p(50)', 'p(95)', 'p(99)', 'max', 'count'],
  discardResponseBodies: false,
};

export default function () {
  const main = exec.scenario.name === 'main';
  // Each scenario walks the list in order from a different place, so runs are comparable.
  const i = (exec.scenario.iterationInTest + (main ? 0 : 1000)) % queries.length;
  const res = http.get(`${__ENV.URL}/search?q=${encodeURIComponent(queries[i])}`, { timeout: '30s' });
  if (!main) return;
  if (res.status !== 200) { failed.add(1); return; }
  const body = res.json();
  ok.add(1);
  // Answers that arrive after the scenario ended do not count as throughput.
  if (exec.scenario.progress < 1) inWindow.add(1);
  latency.add(res.timings.duration);
  if (body.reranked) reranked.add(1);
  for (const [name, ms] of Object.entries(body.timings_ms)) if (stages[name]) stages[name].add(ms);
}

export function handleSummary(data) {
  return { [__ENV.OUT]: JSON.stringify(data.metrics) };
}
