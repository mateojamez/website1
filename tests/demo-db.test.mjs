import { test } from "node:test";
import assert from "node:assert/strict";
import {
  STORAGE_KEY, createClient, resetDemo, nameWords, nameWordMatches, levenshtein,
} from "../projects/wedding-rsvp/demo/js/demo-db.js";
import { SEED } from "../projects/wedding-rsvp/demo/js/demo-seed.js";

function memStorage() {
  const m = new Map();
  return {
    getItem: (k) => (m.has(k) ? m.get(k) : null),
    setItem: (k, v) => void m.set(k, String(v)),
    removeItem: (k) => void m.delete(k),
  };
}
const throwing = {
  getItem() { throw new Error("blocked"); },
  setItem() { throw new Error("blocked"); },
  removeItem() { throw new Error("blocked"); },
};
const EV = ["ring-ceremony", "reception", "open-house"];
function fixture(extra = []) {
  const invitees = [
    { id: "a1", name: "Jordan and Sam Rivers", note: "" },
    { id: "a2", name: "Casey Rivers", note: "" },
    { id: "a3", name: "The Okafor Family", note: "" },
    { id: "a5", name: "Abe Jordana", note: "" },
    ...extra,
  ];
  const plan = { a1: { reception: 2, "open-house": 2 }, a2: { reception: 1 },
    a3: { "ring-ceremony": 5, reception: 5, "open-house": 5 }, a5: { reception: 1 } };
  const invitations = [];
  for (const [id, evs] of Object.entries(plan))
    for (const [event, seats] of Object.entries(evs))
      invitations.push({ id: `${id}-${event}`, invitee_id: id, event, seats });
  for (const x of extra) invitations.push({ id: `${x.id}-r`, invitee_id: x.id, event: "reception", seats: 1 });
  return { version: 1, invitees, invitations,
    responses: [{ invitation_id: "a3-reception", coming: 4, updated_at: "2026-01-01T00:00:00.000Z" }] };
}
function setup(extra = []) {
  const storage = memStorage();
  const client = createClient("u", "k", { storage, seed: fixture(extra) });
  const rpc = (n, a = {}) => client.rpc(n, a);
  return { storage, client, rpc };
}
const names = (r) => r.data.map((x) => x.name);

test("levenshtein basics", () => {
  assert.equal(levenshtein("kitten", "sitting"), 3);
  assert.equal(levenshtein("", "abc"), 3);
  assert.equal(levenshtein("same", "same"), 0);
});
test("nameWords drops punctuation and the words and, family, the", () => {
  assert.deepEqual(nameWords("Pat and Lee Doe and Family"), ["pat", "lee", "doe"]);
  assert.deepEqual(nameWords("O'Brien-Smith"), ["o", "brien", "smith"]);
});
test("nameWordMatches: exact, 3+ letter prefix, 1 typo at 4-6 letters, 2 at 7+", () => {
  assert.equal(nameWordMatches("matt", "matthew"), true);
  assert.equal(nameWordMatches("ma", "matthew"), false);
  assert.equal(nameWordMatches("jordn", "jordan"), true);
  assert.equal(nameWordMatches("jrdn", "jordan"), false);
  assert.equal(nameWordMatches("wihtaker", "whitaker"), true);
  assert.equal(nameWordMatches("abc", "abd"), false);
});
test("find_invitees requires every word and puts exact matches first", async () => {
  const { rpc } = setup();
  assert.deepEqual(names(await rpc("find_invitees", { query: "rivers" })), ["Casey Rivers", "Jordan and Sam Rivers"]);
  assert.deepEqual(names(await rpc("find_invitees", { query: "jordn rivers" })), ["Jordan and Sam Rivers"]);
  assert.deepEqual(names(await rpc("find_invitees", { query: "jordan" })), ["Jordan and Sam Rivers", "Abe Jordana"]);
  const r = await rpc("find_invitees", { query: "casey" });
  assert.deepEqual(Object.keys(r.data[0]), ["invitee_id", "name"]);
  assert.equal(r.error, null);
});
test("find_invitees returns nothing for blank, stop-word-only, or 7+ word queries", async () => {
  const { rpc } = setup();
  for (const query of ["", "and family", "a b c d e f g"])
    assert.deepEqual((await rpc("find_invitees", { query })).data, []);
});
test("find_invitees returns at most 10", async () => {
  const extra = Array.from({ length: 12 }, (_, i) => ({ id: `p${i}`, name: `Pat Lee ${i}`, note: "" }));
  const { rpc } = setup(extra);
  assert.equal((await rpc("find_invitees", { query: "pat lee" })).data.length, 10);
});
test("get_invitation returns events in event order with saved answers", async () => {
  const { rpc } = setup();
  const { data } = await rpc("get_invitation", { invitee: "a3" });
  assert.deepEqual(data, { name: "The Okafor Family", note: "", events: [
    { event: "ring-ceremony", seats: 5, coming: null },
    { event: "reception", seats: 5, coming: 4 },
    { event: "open-house", seats: 5, coming: null } ] });
});
test("get_invitation of an unknown id returns null data and no error", async () => {
  const { rpc } = setup();
  assert.deepEqual(await rpc("get_invitation", { invitee: "nope" }), { data: null, error: null });
});
test("submit_rsvp rejects bad input with the SQL's messages and saves nothing", async () => {
  const { rpc } = setup();
  const before = (await rpc("get_invitation", { invitee: "a1" })).data;
  const cases = [
    ["zz", { reception: 1, "open-house": 1 }, "Unknown invitation"],
    ["a1", null, "Answers must be an object"],
    ["a1", [], "Answers must be an object"],
    ["a1", { reception: 1, "open-house": 1, "ring-ceremony": 1 }, "Answer given for an event not on this invitation"],
    ["a1", { reception: 1, "open-house": 1 }, "Note is longer than 500 characters", "x".repeat(501)],
    ["a1", { reception: 1 }, "Missing answer for open-house"],
    ["a1", { reception: "2", "open-house": 0 }, "Missing answer for reception"],
    ["a1", { reception: 3, "open-house": 0 }, "Answer for reception must be a whole number from 0 to 2"],
    ["a1", { reception: 1.5, "open-house": 0 }, "Answer for reception must be a whole number from 0 to 2"],
    ["a1", { reception: -1, "open-house": 0 }, "Answer for reception must be a whole number from 0 to 2"],
    ["a1", { reception: 1, "open-house": 9 }, "Answer for open-house must be a whole number from 0 to 2"],
  ];
  for (const [invitee, answers, message, note] of cases) {
    const r = await rpc("submit_rsvp", { invitee, answers, note });
    assert.equal(r.error?.message, message);
    assert.deepEqual((await rpc("get_invitation", { invitee: "a1" })).data, before);
  }
});
test("submit_rsvp upserts one answer per invitation and saves the note", async () => {
  const { rpc } = setup();
  assert.deepEqual(await rpc("submit_rsvp", { invitee: "a1", answers: { reception: 2, "open-house": 0 }, note: "hi" }), { data: null, error: null });
  await rpc("submit_rsvp", { invitee: "a1", answers: { reception: 1, "open-house": 2 }, note: null });
  const rows = (await rpc("rsvp_report")).data.filter((r) => r.invitee_id === "a1");
  assert.equal(rows.length, 2);
  assert.deepEqual(rows.map((r) => r.coming), [1, 2]);
  assert.equal(rows[0].note, "");
  assert.match(rows[0].updated_at, /^\d{4}-\d\d-\d\dT/);
});
test("rsvp_report sorts by lowercase name, then event order", async () => {
  const { rpc } = setup();
  const { data } = await rpc("rsvp_report");
  assert.deepEqual(data.slice(0, 4).map((r) => `${r.name}/${r.event}`), [
    "Abe Jordana/reception", "Casey Rivers/reception",
    "Jordan and Sam Rivers/reception", "Jordan and Sam Rivers/open-house" ]);
  assert.deepEqual(Object.keys(data[0]), ["invitee_id", "name", "note", "event", "seats", "coming", "updated_at"]);
  assert.equal(data[0].coming, null);
  assert.equal(data.find((r) => r.invitee_id === "a3" && r.event === "reception").coming, 4);
});
test("two clients on one storage see each other's writes", async () => {
  const storage = memStorage();
  const c1 = createClient("", "", { storage, seed: fixture() });
  const c2 = createClient("", "", { storage, seed: fixture() });
  await c1.rpc("submit_rsvp", { invitee: "a2", answers: { reception: 1 }, note: "" });
  const { data } = await c2.rpc("get_invitation", { invitee: "a2" });
  assert.equal(data.events[0].coming, 1);
});
test("storage that throws falls back to memory", async () => {
  const c = createClient("", "", { storage: throwing, seed: fixture() });
  assert.equal((await c.rpc("submit_rsvp", { invitee: "a2", answers: { reception: 1 }, note: "" })).error, null);
  assert.equal((await c.rpc("get_invitation", { invitee: "a2" })).data.events[0].coming, 1);
  resetDemo(throwing);
});
test("corrupt JSON or another version reseeds", async () => {
  for (const bad of ["{not json", JSON.stringify({ version: 2, invitees: [] })]) {
    const storage = memStorage();
    storage.setItem(STORAGE_KEY, bad);
    const c = createClient("", "", { storage, seed: fixture() });
    assert.equal((await c.rpc("get_invitation", { invitee: "a1" })).data.name, "Jordan and Sam Rivers");
  }
});
test("resetDemo restores the seed", async () => {
  const { storage, rpc } = setup();
  await rpc("submit_rsvp", { invitee: "a2", answers: { reception: 1 }, note: "" });
  resetDemo(storage);
  assert.equal(storage.getItem(STORAGE_KEY), null);
  assert.equal((await rpc("get_invitation", { invitee: "a2" })).data.events[0].coming, null);
});
test("unknown function returns an error", async () => {
  const { rpc } = setup();
  assert.deepEqual(await rpc("drop_all", {}), { data: null, error: { message: "Unknown function drop_all" } });
});
test("SEED meets the demo rules", () => {
  assert.ok(SEED.version === 1 && SEED.invitees.length >= 12);
  const last = SEED.invitees.map((i) => nameWords(i.name).at(-1));
  assert.ok(last.some((w, i) => last.indexOf(w) !== i));
  assert.ok(SEED.invitees.some((i) => nameWords(i.name).some((w) => w.length >= 7)));
  const seats = new Set(SEED.invitations.map((v) => v.seats));
  for (const n of [1, 2, 3, 4, 5]) assert.ok(seats.has(n), `seats ${n}`);
  const answered = new Set(SEED.responses.map((r) => r.invitation_id));
  assert.ok(SEED.invitations.some((v) => answered.has(v.id)));
  assert.ok(SEED.invitations.some((v) => !answered.has(v.id)));
  for (const v of SEED.invitations) assert.ok(EV.includes(v.event));
  const ids = new Set(SEED.invitees.map((i) => i.id));
  for (const v of SEED.invitations) assert.ok(ids.has(v.invitee_id));
  for (const r of SEED.responses) assert.ok(SEED.invitations.some((v) => v.id === r.invitation_id));
  for (const i of SEED.invitees) assert.ok(!/ellis|whitaker/i.test(i.name));
});
test("storage whose writes throw keeps the saved RSVP in memory", async () => {
  const inner = memStorage();
  const storage = { ...inner, setItem() { throw new Error("quota"); } };
  const c = createClient("", "", { storage, seed: fixture() });
  assert.equal((await c.rpc("submit_rsvp", { invitee: "a2", answers: { reception: 1 }, note: "hi" })).error, null);
  assert.equal((await c.rpc("get_invitation", { invitee: "a2" })).data.events[0].coming, 1);
  const row = (await c.rpc("rsvp_report")).data.find((r) => r.invitee_id === "a2");
  assert.equal(row.coming, 1);
  assert.equal(row.note, "hi");
});
