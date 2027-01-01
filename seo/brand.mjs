// Facts, words and links for STRATTIQ. Change them here, then run node seo/build.mjs
const fill = (t, c, l = "") => t.replace(/\{c\}/g, c.name).replace(/\{l\}/g, l);
export const B = {
 "name": "STRATTIQ",
 "facts": {
  "/dubai/ai-consulting": ["In April 2024 Dubai launched the Dubai Universal Blueprint for Artificial Intelligence, starting with a Chief AI Officer in every Dubai government entity.", "Gulf News, 29 April 2024", "https://gulfnews.com/uae/government/sheikh-hamdan-announces-launch-of-dubai-universal-blueprint-for-artificial-intelligence-1.1714404361861"],
  "/dubai": ["The UAE Government launched the UAE Strategy for Artificial Intelligence in October 2017.", "UAE Government portal", "https://u.ae/en/about-the-uae/strategies-initiatives-and-awards/strategies-plans-and-visions/ai/uae-strategy-for-artificial-intelligence"],
  "/abu-dhabi/ai-consulting": ["Abu Dhabi is home to the Mohamed bin Zayed University of Artificial Intelligence (MBZUAI) in Masdar City.", "MBZUAI", "https://mbzuai.ac.ae/news/mbzuai-welcomes-first-cohort-of-students/"]
 },
 "site": "https://www.strattiq.com",
 "out": ".",
 "mode": "folder",
 "noDash": true,
 "theme": "#0F1416",
 "og": "/og-image-website.png",
 "icons": "<link rel=\"icon\" type=\"image/svg+xml\" href=\"/favicon.svg\">",
 "fonts": "https://fonts.googleapis.com/css2?family=Archivo:wght@400;500;600;700;800&display=swap",
 "logo": "<img src=\"/assets/strattiq-logo-reversed.svg\" alt=\"STRATTIQ\">",
 "nav": [
  [
   "What we do",
   "/#suite"
  ],
  [
   "How it works",
   "/#how"
  ],
  [
   "Pricing",
   "/#pricing"
  ]
 ],
 "cta": [
  "Book a call",
  "/#contact"
 ],
 "cta2": [
  "See how it works",
  "/#how"
 ],
 "trust": "Paid once, then a small yearly maintenance fee. Fully in your brand.",
 "end": [
  "Tell us what's hard.",
  "A 30 minute call. We listen, then show you how it could be simple."
 ],
 "foot": "STRATTIQ. Complex business, made simple. Dubai, UAE. hello@strattiq.com",
 "footLinks": [
  [
   "Contact",
   "/#contact"
  ]
 ],
 "whatHeads": [
  "How we do it",
  "What it means for you",
  "We start with the work"
 ],
 "useHead": "Where it helps in {city}",
 "descEnd": "Book a call with STRATTIQ.",
 "time": "Our calls are booked Monday to Friday, in Dubai time.",
 "sectors": {
  "port": "Shipping papers, delivery notes and rate requests read, filed and answered without retyping.",
  "tour": "Booking questions, guest messages and supplier orders handled in one place, in the guest's language.",
  "health": "Appointments, reminders and patient questions organised, with staff in control of anything medical.",
  "edu": "Admissions questions answered, documents collected and class lists kept up to date.",
  "it": "Reports, tickets and handovers connected, so skilled people stop copying between tools.",
  "gov": "Files, approvals and deadlines tracked, with a clear record of who did what.",
  "agri": "Purchases, stock and prices recorded on the phone instead of in a notebook.",
  "ind": "Orders, stock and machine records in one view, with warnings before something runs out.",
  "retail": "Chats, orders and stock joined up, so every message in {city} gets a quick answer.",
  "fin": "Applications read and checked, and client follow ups sent on time, with a person approving.",
  "con": "Site reports, quotations and payments tied to each project, so delays show early.",
  "energy": "Tenders, certificates and maintenance dates tracked, with reminders ahead of time.",
  "craft": "Custom orders followed from design to delivery, with photos and approvals kept together.",
  "media": "Briefs, schedules and client feedback gathered in one place instead of ten chats."
 },
 cityH1: (c) => fill("AI and automation in {c}", c),
 cityLead: (c) => fill("We learn how your business in {c} really works, then build the system and AI that make it simple.", c),
 cityLine: (c) => fill("Each of these has manual work that can be made simple once someone understands it.", c),
 lang: (c, l) => fill("Customers there may write in {l}. The system we build can answer in the language they choose.", c, l),
 local: (s, c) => [fill("Do you work with businesses in {c}?", c), ({"dubai": "Yes, Dubai is where we are based. We can meet you and your team, or start with a 30 minute call."})[c.slug] || fill("Yes. We are based in Dubai and work by video call with businesses in {c}. A 30 minute call is enough to begin.", c)],
};
