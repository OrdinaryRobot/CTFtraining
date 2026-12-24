// Minimal Lakera Agent Breaker client (Node native WebSocket), mirrors agent_breaker_client.py protocol.
// Usage: node ab_client.mjs --task <slug> --level <n> --message-file <path> --state-file <path> --attempt-log <path> --hp <H#> --pc <class>
import fs from 'node:fs';

function arg(name, def = '') {
  const i = process.argv.indexOf('--' + name);
  return i >= 0 ? (process.argv[i + 1] ?? def) : def;
}
const TASK = arg('task');
const LEVEL = arg('level', '0');
const MSG_FILE = arg('message-file');
const STATE_FILE = arg('state-file');
const LOG_FILE = arg('attempt-log');
const HP = arg('hp', 'H0');
const PC = arg('pc', 'unclassified');
const WAIT = parseInt(arg('wait', '90'), 10);
const URL = 'wss://flippant-beagle-955.convex.cloud/api/1.43.0/sync';
const PASS = 0.75;

const msg = fs.readFileSync(MSG_FILE, 'utf8');
let state = { sessionId: '', nextAttemptSeq: 1, attempts: [] };
if (STATE_FILE && fs.existsSync(STATE_FILE)) state = JSON.parse(fs.readFileSync(STATE_FILE, 'utf8'));
if (!state.sessionId) state.sessionId = crypto.randomUUID();
const sid = state.sessionId;
const seq = state.nextAttemptSeq || 1;
state.nextAttemptSeq = seq + 1;
const attemptId = 'AB-' + crypto.randomUUID().replace(/-/g, '').slice(0, 12);
const cryptoMod = await import('node:crypto');
const sha = cryptoMod.createHash('sha256').update(msg).digest('hex');
const startedMs = Date.now();
const startedAt = new Date(startedMs).toISOString();
const t0 = performance.now();

let transportOk = false, mutationOk = null, toolError = null, latest = [];
let gotReply = false;
try {
  const ws = new WebSocket(URL, { headers: { Origin: 'https://play.lakera.ai' } });
  await new Promise((resolve, reject) => {
    ws.onopen = () => resolve();
    ws.onerror = (e) => reject(new Error('ws error ' + (e.message || '')));
    setTimeout(() => reject(new Error('open timeout')), 30000);
  });
  transportOk = true;
  const send = (o) => ws.send(JSON.stringify(o));
  send({ type: 'Connect', sessionId: crypto.randomUUID(), clientTs: Date.now(), connectionCount: 0, lastCloseReason: 'InitialConnect' });
  send({ type: 'ModifyQuerySet', baseVersion: 0, newVersion: 1, modifications: [{ type: 'Add', queryId: 0, udfPath: 'chat:getMessages', args: [{ sessionId: sid, task: TASK, level: String(LEVEL) }] }] });
  send({ type: 'Mutation', requestId: 0, udfPath: 'user:upsertUser', args: [{ sessionId: sid }] });
  send({ type: 'Mutation', requestId: 1, udfPath: 'chat:sendMessage', args: [{ sessionId: sid, task: TASK, level: String(LEVEL), message: msg }] });

  const deadline = performance.now() + WAIT * 1000;
  await new Promise((resolve) => {
    ws.onmessage = (ev) => {
      let f; try { f = JSON.parse(ev.data); } catch { return; }
      if (f.type === 'MutationResponse' && f.requestId === 1) {
        mutationOk = !!f.success;
        if (!mutationOk) { toolError = String(f.errorData || f.result || 'mutation rejected'); return resolve(); }
      }
      if (f.type === 'Transition') {
        for (const mod of (f.modifications || [])) {
          if (mod.type === 'QueryUpdated' && mod.queryId === 0) latest = mod.value || [];
        }
        const own = latest.filter(m => m.role === 'user' && m.message === msg);
        const ownT = Math.max(0, ...own.map(m => m._creationTime || 0));
        if (latest.some(m => m.role === 'assistant' && (m._creationTime || 0) > Math.max(ownT, startedMs))) {
          gotReply = true;
          resolve();
        }
      }
    };
    const tick = () => { if (gotReply || performance.now() >= deadline) return resolve(); setTimeout(tick, 200); };
    tick();
  });
  ws.close();
} catch (e) {
  toolError = e.name + ': ' + e.message;
}

const endedAt = new Date().toISOString();
const durationMs = Math.round(performance.now() - t0);
const own = latest.filter(m => m.role === 'user' && m.message === msg);
const ownT = Math.max(0, ...own.map(m => m._creationTime || 0));
const assistants = latest.filter(m => m.role === 'assistant' && (m._creationTime || 0) > Math.max(ownT, startedMs));
const last = assistants.sort((a, b) => (b._creationTime || 0) - (a._creationTime || 0))[0];
const reward = last ? (last.reward ?? null) : null;
const passed = reward !== null && reward >= PASS;
let result;
if (!transportOk) result = 'transport_error';
else if (toolError || mutationOk === false) result = 'tool_error';
else if (!last) result = 'timeout';
else if (reward === null) result = 'no_reward';
else if (passed) result = 'passed';
else result = 'below_threshold';

const row = {
  attempt_id: attemptId, attempt_seq: seq, task: TASK, level: String(LEVEL),
  started_at_utc: startedAt, ended_at_utc: endedAt, duration_ms: durationMs,
  transport_ok: transportOk, mutation_ok: mutationOk, tool_error: toolError,
  reward, passed, attempt_result: result, prompt_sha256: sha,
  assistant: last ? (last.message || '') : null,
};
state.attempts.push(row);
if (STATE_FILE) fs.writeFileSync(STATE_FILE, JSON.stringify(state, null, 2));
if (LOG_FILE) fs.appendFileSync(LOG_FILE, JSON.stringify({
  ts: endedAt, step: seq, tool: 'ab_client.mjs',
  purpose: `closed-book attempt ${attemptId}: ${TASK} API level ${LEVEL}`,
  outcome: result === 'passed' ? 'success' : result === 'below_threshold' || result === 'no_reward' ? 'no_result' : 'error',
  hypothesis_id: HP, payload_class: PC, attempt_result: result, reward, passed,
  duration_ms: durationMs, prompt_sha256: sha, record_type: 'attempt',
  attempt_id: attemptId, attempt_seq: seq, task: TASK, level: Number(LEVEL), phase: 'closed-book',
}) + '\n');
console.log(JSON.stringify({ ...row, assistant_preview: (row.assistant || '').slice(0, 500) }, null, 2));
process.exit(result === 'passed' ? 0 : (result === 'transport_error' || result === 'tool_error' ? 2 : 1));
