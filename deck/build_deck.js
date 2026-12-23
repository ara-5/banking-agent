// Builds the championship pitch deck from the evidence in ../SUBMISSION.md.
// Run: npm install, then node build_deck.js with NODE_PATH set to this folder's node_modules
// (apply_theme.js needs it to find pptxgenjs), e.g. NODE_PATH=./node_modules node build_deck.js
// Every figure on a slide must come from SUBMISSION.md. Claims that still need evidence
// (an officer's account, time saved, pricing) are prompts in the speaker notes, not slide text.
const path = require("path");
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa6");

// apply_theme.js comes from the pptx skill; point APPLY_THEME_JS at it.
const APPLY_THEME_JS = process.env.APPLY_THEME_JS ||
  "C:/Users/HP/.claude/skills/synced/87386e2d-9ae3-4f90-ace9-067807b082c8_279bb2e7-bb37-43a3-b847-81479d4dd188/pptx/scripts/apply_theme.js";
const { applyTheme } = require(APPLY_THEME_JS);

// Rename the product here: it is used on the title slide, the closing slide and the file name.
const PRODUCT = "Tadqeeq";
const DESCRIPTOR = "Loan pre-screening agent";
const OUT = path.join(__dirname, "Tadqeeq_pitch.pptx");
const IMG = (name) => path.join(__dirname, "images", name);

// The web screen's own colours, so the deck and the product look like one thing.
const THEME = {
  name: PRODUCT,
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "14213D", lt1: "FFFFFF", dk2: "2B3A55", lt2: "F2F5F9",
    accent1: "0B6E69", // teal: the agent
    accent2: "C9A227", // gold: highlights on dark slides
    accent3: "B3261E", // red: fails
    accent4: "1E7A4C", // green: passes
    accent5: "4B3FA8", // purple: a person
    accent6: "5B6476", // muted text
    hlink: "0B6E69", folHlink: "4B3FA8",
  },
};
const HEX = THEME.colors;

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; // 10 x 5.625 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = `${PRODUCT}: pitch`;
pres.author = "Athira Anil Kumar";
const C = pres.SchemeColor;

// ---- layouts ---------------------------------------------------------------------------
pres.defineSlideMaster({
  title: "DARK",
  background: { color: C.text1 },
  objects: [],
  slideNumber: { x: 9.1, y: 5.2, w: 0.5, h: 0.3, color: C.accent6, fontSize: 10, align: "right" },
});
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: C.background1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.3, w: 9, h: 0.75, fontFace: THEME.headFontFace, fontSize: 34, bold: true, color: C.text1, margin: 0, valign: "middle", align: "left" }, text: "" } },
  ],
  slideNumber: { x: 9.1, y: 5.2, w: 0.5, h: 0.3, color: C.accent6, fontSize: 10, align: "right" },
});

// ---- helpers ---------------------------------------------------------------------------
async function icon(Comp, hex, size = 256) {
  if (!Comp) throw new Error("unknown icon");
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(Comp, { color: `#${hex}`, size: String(size) }));
  const png = await sharp(Buffer.from(svg)).png().toBuffer();
  return `image/png;base64,${png.toString("base64")}`;
}
const shadow = () => ({ type: "outer", color: "000000", opacity: 0.18, blur: 6, offset: 2, angle: 90 });
const text = (s, name, value, opts) => s.addText(value, { objectName: name, isTextBox: true, margin: 0, ...opts });

// A dot with an icon in it: the motif, taken from the web screen's step rail.
async function dot(s, name, Icon, x, y, d, fill, alt) {
  s.addShape(pres.ShapeType.ellipse, { objectName: `${name} dot`, x, y, w: d, h: d, fill: { color: fill }, line: { color: fill } });
  const pad = d * 0.27;
  s.addImage({ data: await icon(Icon, "FFFFFF"), x: x + pad, y: y + pad, w: d - 2 * pad, h: d - 2 * pad, altText: `Icon: ${alt}` });
}
function numberDot(s, name, n, x, y, d, fill) {
  s.addShape(pres.ShapeType.ellipse, { objectName: `${name} dot`, x, y, w: d, h: d, fill: { color: fill }, line: { color: fill } });
  text(s, `${name} number`, String(n), { x, y, w: d, h: d, fontSize: 14, bold: true, color: C.background1, align: "center", valign: "middle" });
}
function framedImage(s, name, file, x, y, w, h, alt) {
  s.addShape(pres.ShapeType.roundRect, { objectName: `${name} frame`, x: x - 0.05, y: y - 0.05, w: w + 0.1, h: h + 0.1, rectRadius: 0.06, fill: { color: C.background1 }, line: { color: "DDE2EA", width: 0.75 }, shadow: shadow() });
  s.addImage({ path: IMG(file), x, y, w, h, altText: alt });
}
function callouts(s, items, x, y0, gap, fill) {
  items.forEach(([head, body], i) => {
    const y = y0 + i * gap;
    numberDot(s, `Callout ${i + 1}`, i + 1, x, y, 0.42, fill);
    text(s, `Callout ${i + 1} head`, head, { x: x + 0.6, y: y - 0.02, w: 2.6, h: 0.32, fontSize: 16, bold: true, color: C.text1 });
    text(s, `Callout ${i + 1} body`, body, { x: x + 0.6, y: y + 0.33, w: 2.6, h: 0.62, fontSize: 14, color: C.accent6, valign: "top" });
  });
}

async function build() {
  // ---- 1. title ------------------------------------------------------------------------
  pres.addSection({ title: "Opening" });
  {
    const s = pres.addSlide({ masterName: "DARK", sectionTitle: "Opening" });
    const steps = [THEME.colors.accent1, THEME.colors.accent1, THEME.colors.accent5, THEME.colors.accent1, THEME.colors.accent5];
    steps.forEach((hex, i) => s.addShape(pres.ShapeType.ellipse, { objectName: `Motif ${i + 1}`, x: 0.7 + i * 0.42, y: 1.05, w: 0.24, h: 0.24, fill: { color: hex }, line: { color: hex } }));
    text(s, "Title", PRODUCT, { x: 0.7, y: 1.4, w: 8.6, h: 0.8, fontFace: THEME.headFontFace, fontSize: 46, bold: true, color: C.background1 });
    text(s, "Descriptor", `${DESCRIPTOR}  ·  the name is Arabic for auditing, or checking closely`, { x: 0.7, y: 2.2, w: 8.6, h: 0.35, fontSize: 14, color: C.background2 });
    text(s, "Tagline", "It does the checking. A person does the deciding.", { x: 0.7, y: 2.6, w: 8.6, h: 0.55, fontSize: 24, italic: true, color: C.accent2 });
    text(s, "Summary", "Reads a payslip and a bank statement, checks them against each other and against the UAE Central Bank's limits, and stops for a loan officer.",
      { x: 0.7, y: 3.25, w: 7.4, h: 0.8, fontSize: 16, color: C.background2 });
    text(s, "Entrant", "Athira Anil Kumar", { x: 0.7, y: 4.3, w: 8, h: 0.4, fontSize: 18, bold: true, color: C.background1 });
    text(s, "Category", "Best Business AI Agent  |  Dubai AI Agents Championship", { x: 0.7, y: 4.75, w: 8, h: 0.35, fontSize: 14, color: C.accent6 });
    s.addNotes("Say your name and one line about you. Then: 'Tadqeeq (say tad-KEEK) does the document checking behind every personal loan in the UAE, and leaves every decision to a person.' The dots are the agent's steps: teal is the agent, purple is a person.");
  }

  // ---- 2. problem ----------------------------------------------------------------------
  pres.addSection({ title: "Problem" });
  {
    const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Problem" });
    s.addText("Two documents, checked by hand", { placeholder: "title" });
    text(s, "Intro", "For every personal loan, a credit team answers four questions about a payslip and a bank statement:",
      { x: 0.5, y: 1.15, w: 4.7, h: 0.55, fontSize: 15, color: C.text1 });
    const rows = [
      [fa.FaIdCard, "Are they the applicant's?", "The name on the payslip and on the account."],
      [fa.FaArrowRightArrowLeft, "Do they agree?", "The salary on the payslip arrives in the account."],
      [fa.FaMagnifyingGlass, "Has anything been altered?", "Totals and balances that do not add up."],
      [fa.FaScaleBalanced, "Does the loan fit the rules?", "Central Bank limits on debt, size and term."],
    ];
    for (const [i, [Icon, head, body]] of rows.entries()) {
      const y = 1.85 + i * 0.82;
      await dot(s, `Question ${i + 1}`, Icon, 0.5, y, 0.5, C.accent1, head);
      text(s, `Question ${i + 1} head`, head, { x: 1.15, y: y - 0.04, w: 4.0, h: 0.3, fontSize: 16, bold: true, color: C.text1 });
      text(s, `Question ${i + 1} body`, body, { x: 1.15, y: y + 0.27, w: 4.0, h: 0.3, fontSize: 14, color: C.accent6 });
    }
    framedImage(s, "Payslip", "payslip.png", 5.55, 1.2, 2.9, 2.13, "A sample payslip");
    framedImage(s, "Statement", "statement_tampered.png", 6.75, 2.45, 2.6, 2.02, "A sample bank statement");
    text(s, "Caption", "Synthetic sample documents", { x: 6.75, y: 4.6, w: 2.6, h: 0.3, fontSize: 10, color: C.accent6, align: "right" });
    s.addNotes("Describe the work, not a statistic. Before submitting, replace this with one real account from a loan officer or credit analyst, with their permission: how long the checks take and what gets missed. Do not quote volumes or fraud figures you cannot cite.");
  }

  // ---- 3. how it works -----------------------------------------------------------------
  pres.addSection({ title: "Solution" });
  {
    const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Solution" });
    s.addText("How the agent works", { placeholder: "title" });
    const steps = [
      [fa.FaFileLines, "Read the\ndocuments", "agent"],
      [fa.FaArrowRightArrowLeft, "Cross-check\nthem", "agent"],
      [fa.FaUserPen, "Review\nproblems", "person"],
      [fa.FaScaleBalanced, "Apply UAE\nlimits", "agent"],
      [fa.FaUserCheck, "Officer\ndecides", "person"],
      [fa.FaClipboardList, "Keep an\naudit trail", "agent"],
    ];
    const d = 0.7, step = 1.5, y = 1.35;
    s.addShape(pres.ShapeType.line, { objectName: "Flow line", x: 0.5 + step / 2, y: y + d / 2, w: step * 5, h: 0, line: { color: "C4CBD6", width: 2 } });
    for (const [i, [Icon, label, who]] of steps.entries()) {
      const cx = 0.5 + step / 2 + i * step;
      await dot(s, `Step ${i + 1}`, Icon, cx - d / 2, y, d, who === "person" ? C.accent5 : C.accent1, label.replace("\n", " "));
      text(s, `Step ${i + 1} label`, label, { x: cx - 0.72, y: y + d + 0.12, w: 1.44, h: 0.55, fontSize: 14, bold: true, color: C.text1, align: "center", valign: "top" });
      text(s, `Step ${i + 1} who`, who, { x: cx - 0.72, y: y + d + 0.7, w: 1.44, h: 0.25, fontSize: 11, color: who === "person" ? C.accent5 : C.accent1, align: "center" });
    }
    const card = (name, x, fill, tint, head, body) => {
      s.addShape(pres.ShapeType.roundRect, { objectName: `${name} card`, x, y: 3.45, w: 4.35, h: 1.45, rectRadius: 0.1, fill: { color: tint }, line: { color: tint } });
      text(s, `${name} head`, head, { x: x + 0.3, y: 3.62, w: 3.8, h: 0.35, fontSize: 18, bold: true, color: fill });
      text(s, `${name} body`, body, { x: x + 0.3, y: 4.02, w: 3.8, h: 0.75, fontSize: 14, color: C.text1, valign: "top" });
    };
    card("Agent", 0.5, C.accent1, "E3F1F0", "The agent prepares", "Reads, checks, calculates and explains every number. It never approves or declines.");
    card("People", 5.15, C.accent5, "EFEDFB", "People decide", "They settle document problems and make every decision, each with a name and a reason.");
    s.addNotes("Walk the steps left to right. Teal steps are the agent, purple steps wait for a person. Two documents are read at the same time; every step is saved, so an application can wait days for a person and survive a restart.");
  }

  // ---- 4. demo: clean ------------------------------------------------------------------
  {
    const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Solution" });
    s.addText("Demo: a clean application", { placeholder: "title" });
    framedImage(s, "Officer screen", "officer.png", 0.55, 1.2, 5.4, 3.63, "The loan officer's screen: within policy, four checks passed");
    callouts(s, [
      ["Four checks, with sources", "Debt burden, loan size and term against UAE limits."],
      ["Numbers from code", "The model only reads. Every figure is calculated."],
      ["The officer decides", "Approve or decline, with a reason on record."],
    ], 6.3, 1.3, 1.25, C.accent1);
    s.addNotes("Run 'Try the sample application' live if the models are loaded (about a minute); otherwise play the video. AED 300,000 over 24 months: 14,122.04 a month, 19.2% of gross pay against a 50% limit.");
  }

  // ---- 5. demo: altered ----------------------------------------------------------------
  {
    const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Solution" });
    s.addText("Demo: an altered statement", { placeholder: "title" });
    framedImage(s, "Review screen", "review.png", 0.55, 1.2, 5.4, 3.12, "The review screen: the closing balance does not add up");
    callouts(s, [
      ["AED 10,000 added", "The statement's closing balance was raised."],
      ["It stops, it does not guess", "Totals that do not add up go to a person."],
      ["Correct, accept or decline", "Every value it read is shown and can be fixed."],
    ], 6.3, 1.3, 1.25, C.accent5);
    s.addNotes("'Try a tampered bank statement'. The closing balance reads 96,967.60 but the transactions lead to 86,967.60. A model told the totals are wrong could invent numbers that fit, so the agent never asks it to: a person decides. Be clear that this catches numbers that do not add up, not a forgery whose numbers are consistent.");
  }

  // ---- 6. trust ------------------------------------------------------------------------
  pres.addSection({ title: "Trust and evidence" });
  {
    const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Trust and evidence" });
    s.addText("Why lenders can trust it", { placeholder: "title" });
    const cards = [
      [fa.FaMagnifyingGlass, "The model only reads", "Code does every check and calculation, so a model cannot invent a total that fits."],
      [fa.FaLock, "Documents stay in-house", "OCR and the language model run on the lender's machine. No cloud service sees a document."],
      [fa.FaUserCheck, "People decide, on record", "Every review and decision has a name and a reason. Accepted problems stay visible."],
      [fa.FaScaleBalanced, "UAE limits, with sources", "Each check cites the rule behind it, for compliance to confirm or tighten."],
    ];
    for (const [i, [Icon, head, body]] of cards.entries()) {
      const x = 0.5 + (i % 2) * 4.65, y = 1.25 + Math.floor(i / 2) * 1.9;
      s.addShape(pres.ShapeType.roundRect, { objectName: `Trust ${i + 1} card`, x, y, w: 4.35, h: 1.7, rectRadius: 0.1, fill: { color: C.background2 }, line: { color: C.background2 } });
      await dot(s, `Trust ${i + 1}`, Icon, x + 0.3, y + 0.3, 0.55, C.accent1, head);
      text(s, `Trust ${i + 1} head`, head, { x: x + 1.05, y: y + 0.3, w: 3.1, h: 0.35, fontSize: 18, bold: true, color: C.text1 });
      text(s, `Trust ${i + 1} body`, body, { x: x + 1.05, y: y + 0.72, w: 3.1, h: 0.8, fontSize: 14, color: C.accent6, valign: "top" });
    }
    s.addNotes("If asked 'why not a better model?': the design does not depend on the model behaving. An earlier version let the model write the officer's summary, and it called a loan within policy 'over the limit'. Now it only copies values off the page, and code checks them.");
  }

  // ---- 7. evidence ---------------------------------------------------------------------
  {
    const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Trust and evidence" });
    s.addText("What we measured", { placeholder: "title" });
    const stats = [
      ["78", "automated tests pass", "32 agent, 46 document reader"],
      ["6 of 6", "live runs pass", "with the real OCR and model"],
      ["~1 min", "per application", "on a laptop, model loaded"],
    ];
    stats.forEach(([big, label, sub], i) => {
      const x = 0.5 + i * 3.05;
      text(s, `Stat ${i + 1}`, big, { x, y: 1.2, w: 2.85, h: 0.95, fontFace: THEME.headFontFace, fontSize: 54, bold: true, color: C.accent1 });
      text(s, `Stat ${i + 1} label`, label, { x, y: 2.15, w: 2.85, h: 0.35, fontSize: 16, bold: true, color: C.text1 });
      text(s, `Stat ${i + 1} sub`, sub, { x, y: 2.5, w: 2.85, h: 0.3, fontSize: 14, color: C.accent6 });
    });
    s.addShape(pres.ShapeType.roundRect, { objectName: "Tamper card", x: 0.5, y: 3.2, w: 9, h: 1.05, rectRadius: 0.1, fill: { color: "E7F4EC" }, line: { color: "E7F4EC" } });
    text(s, "Tamper result", [
      { text: "Altered statement: ", options: { bold: true, color: C.accent4 } },
      { text: "stopped for review with the exact mismatch. Corrected by the reviewer, it was checked again and went on within policy.", options: { color: C.text1 } },
    ], { x: 0.8, y: 3.3, w: 8.4, h: 0.85, fontSize: 15, valign: "middle" });
    text(s, "Footnote", "Synthetic documents: one payslip and one statement layout, in English. Laptop with a 4 GB GPU and Llama 3.2 3B. Time saved for loan officers has not been measured yet.",
      { x: 0.5, y: 4.45, w: 8.5, h: 0.5, fontSize: 11, color: C.accent6 });
    s.addNotes("Every number here is in SUBMISSION.md. The first application after start-up took 4.5 minutes in one test, so warm the models before presenting. Add 'time per application with and without the agent' once 2-3 loan officers have tried it.");
  }

  // ---- 8. limits -----------------------------------------------------------------------
  {
    const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Trust and evidence" });
    s.addText("What it does not do yet", { placeholder: "title" });
    const head = (t, fill) => ({ text: t, options: { bold: true, color: HEX.lt1, fill: { color: fill }, fontSize: 15 } });
    const rows = [
      ["Synthetic documents only", "Real, anonymised documents, with consent"],
      ["English only", "Arabic payslips and statements"],
      ["Existing debts as declared", "A check with the Al Etihad Credit Bureau"],
      ["Limits from public summaries", "Confirmation by a compliance officer"],
      ["No login; slow first start", "Login and access control; warm start"],
    ];
    s.addTable([
      [head("Not yet", HEX.accent6), head("Next", HEX.accent1)],
      ...rows.map(([a, b]) => [{ text: a, options: { color: HEX.dk1 } }, { text: b, options: { color: HEX.dk1 } }]),
    ], {
      objectName: "Limits table", x: 0.5, y: 1.25, w: 9, colW: [4.5, 4.5], rowH: 0.52, fontSize: 15, valign: "middle",
      margin: [0, 0.15, 0, 0.15], border: { type: "solid", pt: 0.75, color: "DDE2EA" },
    });
    s.addNotes("Say these before the judges ask. The tampering check catches numbers that do not add up; it does not detect a forgery whose numbers are consistent.");
  }

  // ---- 9. business model ---------------------------------------------------------------
  pres.addSection({ title: "Business" });
  {
    const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Business" });
    s.addText("Business model", { placeholder: "title" });
    text(s, "Buyer", "Who pays: retail credit teams at UAE banks and finance companies.", { x: 0.5, y: 1.15, w: 9, h: 0.4, fontSize: 16, color: C.text1 });
    const options = [
      [fa.FaBuildingColumns, "Licence per lender", "Installed on the lender's own servers, so documents never leave."],
      [fa.FaFileInvoiceDollar, "Price per application", "Grows with volume, and is easy to trial on one product line."],
    ];
    for (const [i, [Icon, head, body]] of options.entries()) {
      const x = 0.5 + i * 4.65;
      s.addShape(pres.ShapeType.roundRect, { objectName: `Model ${i + 1} card`, x, y: 1.75, w: 4.35, h: 1.75, rectRadius: 0.1, fill: { color: C.background2 }, line: { color: C.background2 } });
      await dot(s, `Model ${i + 1}`, Icon, x + 0.3, 2.05, 0.6, C.accent1, head);
      text(s, `Model ${i + 1} head`, head, { x: x + 1.1, y: 2.05, w: 3.0, h: 0.38, fontSize: 18, bold: true, color: C.text1 });
      text(s, `Model ${i + 1} body`, body, { x: x + 1.1, y: 2.48, w: 3.0, h: 0.85, fontSize: 14, color: C.accent6, valign: "top" });
    }
    text(s, "Open question", [
      { text: "To be tested, not assumed: ", options: { bold: true, color: C.accent5 } },
      { text: "which model and price lenders accept comes from conversations in February and March.", options: { color: C.text1 } },
    ], { x: 0.5, y: 3.8, w: 9, h: 0.6, fontSize: 15, valign: "middle" });
    s.addNotes("Do not show unit economics you have not checked. After talking to lenders, replace the open question with what they said.");
  }

  // ---- 10. roadmap ---------------------------------------------------------------------
  {
    const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Business" });
    s.addText("Road to the final", { placeholder: "title" });
    const stops = [
      ["January", ["Submit the prototype, deck and demo video"]],
      ["February to March", ["Sessions with 2 to 3 loan officers", "Real anonymised documents", "Arabic documents"]],
      ["April", ["Credit bureau check", "Existing loans read from the statement", "Login and access control"]],
      ["May", ["Grand final: a live demo on stage"]],
    ];
    const w = 2.25, y = 1.45;
    s.addShape(pres.ShapeType.line, { objectName: "Timeline", x: 0.5 + 0.2, y: y + 0.2, w: w * 3, h: 0, line: { color: "C4CBD6", width: 2 } });
    stops.forEach(([when, items], i) => {
      const x = 0.5 + i * w;
      const fill = i === stops.length - 1 ? C.accent2 : C.accent1;
      s.addShape(pres.ShapeType.ellipse, { objectName: `Stop ${i + 1} dot`, x, y, w: 0.4, h: 0.4, fill: { color: fill }, line: { color: fill } });
      text(s, `Stop ${i + 1} when`, when, { x, y: y + 0.6, w: w - 0.2, h: 0.35, fontSize: 16, bold: true, color: C.text1 });
      text(s, `Stop ${i + 1} items`, items.map((t, k) => ({ text: t, options: { bullet: { indent: 14 }, breakLine: k < items.length - 1 } })),
        { x, y: y + 1.0, w: w - 0.2, h: 1.9, fontSize: 14, color: C.accent6, valign: "top", paraSpaceAfter: 6 });
    });
    s.addNotes("The championship timeline: submission in January, semi-final pitch in March, final in the first week of May.");
  }

  // ---- 11. close -----------------------------------------------------------------------
  pres.addSection({ title: "Close" });
  {
    const s = pres.addSlide({ masterName: "DARK", sectionTitle: "Close" });
    text(s, "Close line", "It does the checking, so a person can do the deciding.", { x: 0.7, y: 1.5, w: 8.6, h: 1.4, fontFace: THEME.headFontFace, fontSize: 36, bold: true, color: C.background1 });
    text(s, "Product", `${PRODUCT}  ·  ${DESCRIPTOR.toLowerCase()}`, { x: 0.7, y: 3.1, w: 8.6, h: 0.4, fontSize: 18, color: C.accent2 });
    text(s, "Links", "github.com/ara-5/banking-agent   ·   github.com/ara-5/BankDoc-AI", { x: 0.7, y: 3.6, w: 8.6, h: 0.4, fontSize: 14, color: C.background2 });
    s.addNotes("Thank the judges. Invite them to try the tampered statement themselves.");
  }

  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log(`wrote ${OUT}`);
}

build().catch((e) => { console.error(e); process.exit(1); });
