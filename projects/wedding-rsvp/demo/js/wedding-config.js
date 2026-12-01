/**
 * Wedding-specific details for the demo, all fictional.
 * js/apply-wedding-config.js reads these values into each page on load.
 *
 * Event flags:
 * - `rsvp: true`    - guests invited to it answer for it on rsvp.html, and it
 *                     appears on the dashboard. `rsvpName` is the label on the
 *                     RSVP form when it differs from `name`.
 * - `primary: true` - the event most guests attend.
 */

const partnerA = { first: "Rowan", last: "Ellery" };
const partnerB = { first: "Sage", last: "Whitlock" };

const events = [
  {
    slug: "ring-ceremony",
    name: "Morning Ring Ceremony",
    public: true,
    rsvp: true,
    primary: false,
    date: { iso: "2027-05-15", display: "Saturday, May 15, 2027" },
    time: "10:30 AM – 12:00 PM",
    venue: { name: "Fernhollow Garden", addressLine1: "", addressLine2: "" },
  },
  {
    slug: "reception",
    name: "Evening Reception",
    public: true,
    rsvp: true,
    primary: true,
    date: { iso: "2027-05-15", display: "Saturday, May 15, 2027" },
    time: "7:00 PM – 9:30 PM",
    venue: { name: "The Larkspur Hall", addressLine1: "", addressLine2: "" },
  },
];

const primaryEvent = events.find((e) => e.primary) ?? events[0];

export const WEDDING = {
  couple: {
    partnerA,
    partnerB,
    footerNames: `${partnerA.first} ${partnerA.last} & ${partnerB.first} ${partnerB.last}`,
  },

  events,
  date: primaryEvent.date,
  city: "Brindlemoor",

  openHouse: {
    slug: "open-house",
    name: "Open House",
    rsvp: true,
    date: { iso: "2027-06-05", display: "Saturday, June 5, 2027" },
    time: "10:00 AM – 12:00 PM",
    venue: { name: "Quillwick Commons", addressLine1: "", addressLine2: "" },
  },

  rsvp: {
    deadline: "April 1, 2027", // empty hides the deadline line
  },

  theme: {
    colorVellum: "#f3efe2",
    colorInk: "#1e3527",
    colorSage: "#8fa37c",
    colorLavender: "#a693c9",
    colorGilt: "#a8843a",
  },
};
