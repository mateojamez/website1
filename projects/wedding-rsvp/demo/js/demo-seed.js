// Fictional guests for the RSVP demo. Not real people.
const inv = (id, invitee_id, event, seats) => ({ id, invitee_id, event, seats });

export const SEED = {
  version: 1,
  invitees: [
    { id: "g01", name: "Maya and Theo Lindqvist", note: "" },
    { id: "g02", name: "Priya Raman", note: "" },
    { id: "g03", name: "The Delacroix-Abernathy Family", note: "" },
    { id: "g04", name: "Marcus Webb", note: "" },
    { id: "g05", name: "Lena and Omar Haddad", note: "" },
    { id: "g06", name: "Nora Haddad", note: "" },
    { id: "g07", name: "The Castellanos Family", note: "" },
    { id: "g08", name: "Eli Brandt", note: "" },
    { id: "g09", name: "Tomas and Ingrid Solberg", note: "" },
    { id: "g10", name: "Fiona McAllister", note: "" },
    { id: "g11", name: "Devon Park", note: "" },
    { id: "g12", name: "Ruth and Gabriel Mendoza", note: "" },
  ],
  invitations: [
    inv("g01-ring", "g01", "ring-ceremony", 2), inv("g01-rec", "g01", "reception", 2), inv("g01-open", "g01", "open-house", 2),
    inv("g02-rec", "g02", "reception", 1),
    inv("g03-ring", "g03", "ring-ceremony", 5), inv("g03-rec", "g03", "reception", 5), inv("g03-open", "g03", "open-house", 5),
    inv("g04-rec", "g04", "reception", 2), inv("g04-open", "g04", "open-house", 1),
    inv("g05-rec", "g05", "reception", 2),
    inv("g06-rec", "g06", "reception", 1), inv("g06-open", "g06", "open-house", 1),
    inv("g07-ring", "g07", "ring-ceremony", 4), inv("g07-rec", "g07", "reception", 4),
    inv("g08-open", "g08", "open-house", 3),
    inv("g09-rec", "g09", "reception", 3), inv("g09-open", "g09", "open-house", 3),
    inv("g10-rec", "g10", "reception", 1),
    inv("g11-rec", "g11", "reception", 2),
    inv("g12-ring", "g12", "ring-ceremony", 2), inv("g12-rec", "g12", "reception", 2), inv("g12-open", "g12", "open-house", 2),
  ],
  responses: [
    { invitation_id: "g01-ring", coming: 2, updated_at: "2026-03-02T14:20:00.000Z" },
    { invitation_id: "g01-rec", coming: 2, updated_at: "2026-03-02T14:20:00.000Z" },
    { invitation_id: "g01-open", coming: 0, updated_at: "2026-03-02T14:20:00.000Z" },
    { invitation_id: "g03-ring", coming: 4, updated_at: "2026-03-05T09:41:00.000Z" },
    { invitation_id: "g03-rec", coming: 5, updated_at: "2026-03-05T09:41:00.000Z" },
    { invitation_id: "g03-open", coming: 3, updated_at: "2026-03-05T09:41:00.000Z" },
    { invitation_id: "g05-rec", coming: 1, updated_at: "2026-03-07T18:05:00.000Z" },
    { invitation_id: "g10-rec", coming: 0, updated_at: "2026-03-08T11:30:00.000Z" },
  ],
};
