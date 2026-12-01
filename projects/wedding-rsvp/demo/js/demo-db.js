// In-browser stand-in for the source repo's database functions (snapshot cae2b15). Same rules, fictional data.
import { SEED } from "./demo-seed.js";

export const STORAGE_KEY = "wedding-rsvp-demo-v1";
const EVENTS = ["ring-ceremony", "reception", "open-house"];
const STOP = new Set(["and", "family", "the"]);
const clone = (x) => JSON.parse(JSON.stringify(x));
const evIdx = (e) => EVENTS.indexOf(e);

export function nameWords(value) {
  return String(value ?? "").toLowerCase().replace(/[^a-z0-9]+/g, " ").trim()
    .split(" ").filter((w) => w !== "" && !STOP.has(w));
}

export function levenshtein(a, b) {
  let prev = Array.from({ length: b.length + 1 }, (_, j) => j);
  for (let i = 1; i <= a.length; i++) {
    const cur = [i];
    for (let j = 1; j <= b.length; j++) {
      cur[j] = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
    }
    prev = cur;
  }
  return prev[b.length];
}

export function nameWordMatches(typed, actual) {
  return typed === actual
    || (typed.length >= 3 && actual.slice(0, typed.length) === typed)
    || (typed.length >= 4 && levenshtein(typed, actual) <= (typed.length >= 7 ? 2 : 1));
}

const fail = (message) => { throw new Error(message); };
const lt = (a, b) => (a < b ? -1 : a > b ? 1 : 0);

function findInvitees(db, { query } = {}) {
  const typed = [...new Set(nameWords(String(query ?? "").slice(0, 200)))];
  if (typed.length < 1 || typed.length > 6) return [];
  return db.invitees.map((i) => {
    const words = nameWords(i.name);
    return {
      i,
      hits: typed.filter((t) => words.some((a) => nameWordMatches(t, a))).length,
      exact: typed.filter((t) => words.includes(t)).length,
    };
  }).filter((s) => s.hits === typed.length)
    .sort((x, y) => y.exact - x.exact || lt(x.i.name, y.i.name))
    .slice(0, 10).map((s) => ({ invitee_id: s.i.id, name: s.i.name }));
}

function getInvitation(db, { invitee } = {}) {
  const i = db.invitees.find((x) => x.id === invitee);
  if (!i) return null;
  const events = db.invitations.filter((v) => v.invitee_id === i.id)
    .sort((a, b) => evIdx(a.event) - evIdx(b.event))
    .map((v) => {
      const r = db.responses.find((x) => x.invitation_id === v.id);
      return { event: v.event, seats: v.seats, coming: r ? r.coming : null };
    });
  return { name: i.name, note: i.note, events };
}

function submitRsvp(db, { invitee, answers, note } = {}) {
  const i = db.invitees.find((x) => x.id === invitee);
  if (!i) fail("Unknown invitation");
  if (answers === null || typeof answers !== "object" || Array.isArray(answers)) fail("Answers must be an object");
  const mine = db.invitations.filter((v) => v.invitee_id === i.id)
    .sort((a, b) => evIdx(a.event) - evIdx(b.event));
  if (Object.keys(answers).some((k) => !mine.some((v) => v.event === k))) {
    fail("Answer given for an event not on this invitation");
  }
  if (String(note ?? "").length > 500) fail("Note is longer than 500 characters");
  const planned = mine.map((v) => {
    const a = answers[v.event];
    if (typeof a !== "number" || !Number.isFinite(a)) fail(`Missing answer for ${v.event}`);
    if (!Number.isInteger(a) || a < 0 || a > v.seats) {
      fail(`Answer for ${v.event} must be a whole number from 0 to ${v.seats}`);
    }
    return [v.id, a];
  });
  const now = new Date().toISOString();
  for (const [invitation_id, coming] of planned) {
    const r = db.responses.find((x) => x.invitation_id === invitation_id);
    if (r) { r.coming = coming; r.updated_at = now; }
    else db.responses.push({ invitation_id, coming, updated_at: now });
  }
  i.note = note ?? "";
  return null;
}

function rsvpReport(db) {
  const rows = [];
  for (const i of db.invitees) {
    for (const v of db.invitations.filter((x) => x.invitee_id === i.id)) {
      const r = db.responses.find((x) => x.invitation_id === v.id);
      rows.push({
        invitee_id: i.id, name: i.name, note: i.note, event: v.event, seats: v.seats,
        coming: r ? r.coming : null, updated_at: r ? r.updated_at : null,
      });
    }
  }
  return rows.sort((a, b) => lt(a.name.toLowerCase(), b.name.toLowerCase()) || evIdx(a.event) - evIdx(b.event));
}

export function resetDemo(storage = globalThis.localStorage) {
  try { storage.removeItem(STORAGE_KEY); } catch { /* storage unavailable */ }
}

export function createClient(_url, _key, opts = {}) {
  const storage = opts.storage ?? globalThis.localStorage;
  const seed = opts.seed ?? SEED;
  let memory = null; // used only when storage throws

  function load() {
    if (memory !== null) return memory; // a save failed or storage is unreadable: stay in memory
    try {
      const raw = storage.getItem(STORAGE_KEY);
      if (raw !== null) {
        const parsed = JSON.parse(raw);
        if (parsed && parsed.version === 1) return parsed;
      }
      return clone(seed);
    } catch {
      memory ??= clone(seed);
      return memory;
    }
  }
  function save(db) {
    try { storage.setItem(STORAGE_KEY, JSON.stringify(db)); }
    catch { memory = db; }
  }

  async function rpc(name, args = {}) {
    try {
      const db = load();
      switch (name) {
        case "find_invitees": return { data: findInvitees(db, args), error: null };
        case "get_invitation": return { data: getInvitation(db, args), error: null };
        case "rsvp_report": return { data: rsvpReport(db), error: null };
        case "submit_rsvp": {
          submitRsvp(db, args);
          save(db);
          return { data: null, error: null };
        }
        default: return { data: null, error: { message: `Unknown function ${name}` } };
      }
    } catch (e) {
      return { data: null, error: { message: e.message } };
    }
  }
  return { rpc };
}
