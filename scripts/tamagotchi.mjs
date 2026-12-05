#!/usr/bin/env node
// Renders tamagotchi.svg: a pet that hatches, grows and evolves with the stars
// on THIS repo (the profile repo). Its food is only a star on this repo: stars
// on any other repo do not count.
//
// It also lives a little: it gets hungry slowly, sleeps at night or when it is
// worn out, and anyone can play with it by commenting "/play" on an issue here.
// State lives in tamagotchi-state.json and is committed next to the card.
//
// Usage: node scripts/tamagotchi.mjs                        (reads stars + applies the clock)
//        TAMAGOTCHI_STARS=7 node scripts/tamagotchi.mjs     (offline preview)
//        TAMAGOTCHI_ACTION=play node scripts/tamagotchi.mjs (offline interaction)

import { existsSync, readFileSync, writeFileSync } from "node:fs";

const OWNER = process.env.TAMAGOTCHI_OWNER ?? "jason1015-coder";
// Only stars on this one repo feed the pet. Defaults to the profile repo.
const REPO = process.env.TAMAGOTCHI_REPO ?? `${OWNER}/${OWNER}`;
// Sleep follows this clock. Set TAMAGOTCHI_TZ (e.g. Asia/Kuala_Lumpur) to make
// "night" match the owner's real night instead of UTC.
const TZ = process.env.TAMAGOTCHI_TZ ?? "UTC";

const OUT = "tamagotchi.svg";
const STATE = "tamagotchi-state.json";

const DECAY_MS = 8 * 60 * 60 * 1000; // one hunger point every 8h: 3 points a day, slowly
const FEED_POINTS = 12; // one star fills it up for days
const PLAY_HUNGER = 2; // playing speeds hunger up slightly
const MAX_HUNGER = 100;
const PLAYS_PER_DAY = 3; // the 4th attempt makes it tired
const NAP_MS = 45 * 60 * 1000; // how long a fatigue nap lasts
const NIGHT_START = 22; // 22:00 ...
const NIGHT_END = 7; // ... until 07:00 local time

const STAGES = [
  { at: 0, name: "EGG", blurb: "unhatched, waiting for its first star" },
  { at: 5, name: "HATCHLING", blurb: "just hatched, still wobbly" },
  { at: 15, name: "SPROUT", blurb: "growing fast, curious about everything" },
  { at: 40, name: "CHONK", blurb: "well fed and very pleased with itself" },
  { at: 100, name: "LEGEND", blurb: "crowned, glowing, insufferable about it" },
];

const BODY = "#7ee787";
const SHADE = "#3fb950";
const DARK = "#0d1117";
const GOLD = "#f2cc60";
const AMBER = "#d29922";
const RED = "#f85149";

const clamp = (n, lo, hi) => Math.min(hi, Math.max(lo, n));

function localDay(date = new Date()) {
  const f = new Intl.DateTimeFormat("en-CA", {
    timeZone: TZ,
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
  });
  const p = Object.fromEntries(f.formatToParts(date).map((x) => [x.type, x.value]));
  return `${p.year}-${p.month}-${p.day}`;
}

function localHour(date = new Date()) {
  const f = new Intl.DateTimeFormat("en-GB", { timeZone: TZ, hour12: false, hour: "2-digit" });
  return Number(f.format(date)) % 24;
}

// Only the profile repo's stars count, so one API call is enough.
async function stars() {
  if (process.env.TAMAGOTCHI_STARS) return Number(process.env.TAMAGOTCHI_STARS);
  const res = await fetch(`https://api.github.com/repos/${REPO}`, {
    headers: {
      accept: "application/vnd.github+json",
      "user-agent": "stargotchi",
      ...(process.env.GITHUB_TOKEN ? { authorization: `Bearer ${process.env.GITHUB_TOKEN}` } : {}),
    },
  });
  if (!res.ok) throw new Error(`GitHub API responded ${res.status}`);
  const repo = await res.json();
  return repo.stargazers_count ?? 0;
}

function loadState() {
  const base = {
    hunger: 20,
    nextDecayAt: new Date(Date.now() + DECAY_MS).toISOString(),
    lastStars: null,
    bowl: 0,
    sleeping: false,
    napUntil: null,
    plays: { date: localDay(), count: 0 },
  };
  if (!existsSync(STATE)) return base;
  try {
    const raw = JSON.parse(readFileSync(STATE, "utf8"));
    return {
      hunger: clamp(Number(raw.hunger ?? base.hunger), 0, MAX_HUNGER),
      nextDecayAt:
        typeof raw.nextDecayAt === "string" ? raw.nextDecayAt : base.nextDecayAt,
      lastStars: Number.isFinite(raw.lastStars) ? raw.lastStars : null,
      bowl: Math.max(0, Number(raw.bowl ?? 0)),
      sleeping: Boolean(raw.sleeping),
      napUntil: typeof raw.napUntil === "string" ? raw.napUntil : null,
      plays: {
        date: typeof raw.plays?.date === "string" ? raw.plays.date : base.plays.date,
        count: clamp(Number(raw.plays?.count ?? 0), 0, PLAYS_PER_DAY),
      },
    };
  } catch {
    return base;
  }
}

function readEvent() {
  const path = process.env.GITHUB_EVENT_PATH;
  if (!path || !existsSync(path)) return null;
  try {
    return JSON.parse(readFileSync(path, "utf8"));
  } catch {
    return null;
  }
}

async function replyToComment(issue, body) {
  if (!issue || !process.env.GITHUB_TOKEN) return;
  const [owner, repo] = (process.env.GITHUB_REPOSITORY ?? REPO).split("/");
  try {
    await fetch(`https://api.github.com/repos/${owner}/${repo}/issues/${issue}/comments`, {
      method: "POST",
      headers: {
        accept: "application/vnd.github+json",
        authorization: `Bearer ${process.env.GITHUB_TOKEN}`,
        "user-agent": "stargotchi",
        "content-type": "application/json",
      },
      body: JSON.stringify({ body }),
    });
  } catch (err) {
    console.warn(`Could not reply to #${issue}: ${err.message}`);
  }
}

function star(cx, cy, outer = 9, inner = 4.2, fill = GOLD) {
  const pts = [];
  for (let i = 0; i < 10; i++) {
    const r = i % 2 === 0 ? outer : inner;
    const a = (Math.PI / 5) * i - Math.PI / 2;
    pts.push(`${(cx + r * Math.cos(a)).toFixed(2)},${(cy + r * Math.sin(a)).toFixed(2)}`);
  }
  return `<polygon points="${pts.join(" ")}" fill="${fill}"/>`;
}

function eyes(dx = 9, y = -4, r = 3.2) {
  return `<g class="eyes">
      <circle cx="${-dx}" cy="${y}" r="${r}" fill="${DARK}"/>
      <circle cx="${dx}" cy="${y}" r="${r}" fill="${DARK}"/>
    </g>`;
}

function pet(stage) {
  switch (stage) {
    case 0:
      return `<g transform="translate(108,122)">
        <path d="M0,-40 C23,-40 31,-12 31,7 C31,27 17,39 0,39 C-17,39 -31,27 -31,7 C-31,-12 -23,-40 0,-40 Z"
              fill="#e6edf3" stroke="#c9d1d9" stroke-width="2"/>
        <path d="M-15,-6 l11,9 l-9,7 l12,8" fill="none" stroke="#9aa4af" stroke-width="2.5" stroke-linecap="round"/>
        <path d="M-9,22 q9,5 18,0" fill="none" stroke="#c9d1d9" stroke-width="2" stroke-linecap="round" opacity=".7"/>
      </g>`;
    case 1:
      return `<g transform="translate(108,124)">
        <path d="M16,-20 l14,-9 l-3,17" fill="${SHADE}" stroke="${SHADE}" stroke-width="2" stroke-linejoin="round"/>
        <path d="M-16,-20 l-14,-9 l3,17" fill="${SHADE}" stroke="${SHADE}" stroke-width="2" stroke-linejoin="round"/>
        <ellipse cx="0" cy="2" rx="27" ry="25" fill="${BODY}" stroke="${SHADE}" stroke-width="2"/>
        ${eyes(9, -4, 3.4)}
        <path d="M-7,10 q7,7 14,0" fill="none" stroke="${DARK}" stroke-width="2.5" stroke-linecap="round"/>
        <ellipse cx="-14" cy="26" rx="9" ry="5" fill="${SHADE}"/>
        <ellipse cx="14" cy="26" rx="9" ry="5" fill="${SHADE}"/>
      </g>`;
    case 2:
      return `<g transform="translate(108,122)">
        <path d="M20,-24 l16,-8 l-4,18" fill="${SHADE}" stroke="${SHADE}" stroke-width="2" stroke-linejoin="round"/>
        <path d="M-20,-24 l-16,-8 l4,18" fill="${SHADE}" stroke="${SHADE}" stroke-width="2" stroke-linejoin="round"/>
        <ellipse cx="0" cy="2" rx="31" ry="27" fill="${BODY}" stroke="${SHADE}" stroke-width="2"/>
        <ellipse cx="-18" cy="8" rx="5" ry="3.5" fill="#f778ba" opacity=".55"/>
        <ellipse cx="18" cy="8" rx="5" ry="3.5" fill="#f778ba" opacity=".55"/>
        ${eyes(10, -4, 3.6)}
        <path d="M-8,10 q8,9 16,0" fill="none" stroke="${DARK}" stroke-width="2.5" stroke-linecap="round"/>
        <ellipse cx="-16" cy="28" rx="10" ry="5" fill="${SHADE}"/>
        <ellipse cx="16" cy="28" rx="10" ry="5" fill="${SHADE}"/>
      </g>`;
    case 3:
      return `<g transform="translate(108,120)">
        <path d="M24,-26 l14,-12 l-2,20" fill="${SHADE}" stroke="${SHADE}" stroke-width="2" stroke-linejoin="round"/>
        <path d="M-24,-26 l-14,-12 l2,20" fill="${SHADE}" stroke="${SHADE}" stroke-width="2" stroke-linejoin="round"/>
        <path d="M33,4 q16,-6 12,10 q-3,9 -12,4" fill="${BODY}" stroke="${SHADE}" stroke-width="2"/>
        <ellipse cx="0" cy="2" rx="36" ry="29" fill="${BODY}" stroke="${SHADE}" stroke-width="2"/>
        <ellipse cx="-21" cy="10" rx="6" ry="4" fill="#f778ba" opacity=".55"/>
        <ellipse cx="21" cy="10" rx="6" ry="4" fill="#f778ba" opacity=".55"/>
        ${eyes(11, -5, 4)}
        <circle cx="-8" cy="-7" r="1.2" fill="#e6edf3"/>
        <circle cx="14" cy="-7" r="1.2" fill="#e6edf3"/>
        <path d="M-9,11 q9,10 18,0" fill="none" stroke="${DARK}" stroke-width="2.8" stroke-linecap="round"/>
        <ellipse cx="-18" cy="30" rx="11" ry="5.5" fill="${SHADE}"/>
        <ellipse cx="18" cy="30" rx="11" ry="5.5" fill="${SHADE}"/>
      </g>`;
    default:
      return `<g transform="translate(108,120)">
        <ellipse cx="0" cy="6" rx="46" ry="38" fill="none" stroke="${GOLD}" stroke-width="1.5" opacity=".35"/>
        <path d="M25,-27 l15,-13 l-2,21" fill="${SHADE}" stroke="${SHADE}" stroke-width="2" stroke-linejoin="round"/>
        <path d="M-25,-27 l-15,-13 l2,21" fill="${SHADE}" stroke="${SHADE}" stroke-width="2" stroke-linejoin="round"/>
        <path d="M35,4 q17,-6 13,10 q-3,10 -13,5" fill="${BODY}" stroke="${SHADE}" stroke-width="2"/>
        <ellipse cx="0" cy="2" rx="37" ry="30" fill="${BODY}" stroke="${SHADE}" stroke-width="2"/>
        <ellipse cx="-22" cy="10" rx="6" ry="4" fill="#f778ba" opacity=".6"/>
        <ellipse cx="22" cy="10" rx="6" ry="4" fill="#f778ba" opacity=".6"/>
        ${eyes(11, -5, 4)}
        <circle cx="-8" cy="-7" r="1.2" fill="#e6edf3"/>
        <circle cx="14" cy="-7" r="1.2" fill="#e6edf3"/>
        <path d="M-10,11 q10,11 20,0" fill="none" stroke="${DARK}" stroke-width="2.8" stroke-linecap="round"/>
        <ellipse cx="-18" cy="31" rx="11" ry="5.5" fill="${SHADE}"/>
        <ellipse cx="18" cy="31" rx="11" ry="5.5" fill="${SHADE}"/>
        <path d="M-17,-29 l6,-19 l11,12 l11,-12 l6,19 Z" fill="${GOLD}" stroke="#b7791f" stroke-width="1.5" stroke-linejoin="round"/>
        ${star(-44, -18, 6, 2.6, GOLD)}
        ${star(46, -22, 4.5, 2, GOLD)}
        ${star(38, 26, 3.5, 1.6, GOLD)}
      </g>`;
  }
}

function hungerColor(hunger) {
  if (hunger >= 70) return RED;
  if (hunger >= 40) return AMBER;
  return BODY;
}

function render({ stars: count, hunger, sleeping, sleepReason, plays, bowl }) {
  const stage = STAGES.reduce((s, cur) => (count >= cur.at ? cur : s), STAGES[0]);
  const index = STAGES.indexOf(stage);
  const next = STAGES[index + 1];
  // Each stage fills as its own stars arrive, so the bar always shows local progress.
  const fed = next ? Math.min(1, Math.max(0, (count - stage.at) / (next.at - stage.at))) : 1;
  const barWidth = Math.round(228 * fed);
  const hint = next
    ? `${next.at - count} more to reach ${next.name.toLowerCase()}`
    : "fully grown, still hungry";

  const mood =
    hunger >= 80 ? "starving" : hunger >= 50 ? "hungry" : hunger >= 25 ? "peckish" : "content";
  const status = sleeping
    ? sleepReason === "night"
      ? "asleep for the night"
      : "napping, worn out"
    : "awake";
  const hungerBar = Math.round(228 * (hunger / MAX_HUNGER));
  const hc = hungerColor(hunger);
  const title = `Star Tamagotchi: ${stage.name.toLowerCase()}, ${mood}, ${status} (${count} star${count === 1 ? "" : "s"} on ${REPO})`;

  const bowlArt =
    bowl > 0
      ? `<g transform="translate(74,198)">
          <path d="M-16,-4 h32 a16,11 0 0 1 -32,0 Z" fill="#161b22" stroke="${SHADE}" stroke-width="1.5"/>
          ${[...Array(Math.min(bowl, 3))].map((_, i) => star(-8 + i * 8, -12, 5, 2.3)).join("")}
          <text x="20" y="1" fill="#8b949e" font-size="9">x${bowl}</text>
        </g>`
      : "";

  return `<svg xmlns="http://www.w3.org/2000/svg" width="520" height="288" viewBox="0 0 520 288" role="img" aria-labelledby="ttl dsc">
  <title id="ttl">${title}</title>
  <desc id="dsc">A pixel pet, currently a ${stage.name.toLowerCase()} — ${stage.blurb}. It is ${status} and ${mood}; it grows as ${REPO} gains stars, and sleeps at night or when worn out from play.</desc>
  <style>
    text { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }
    .eyes { animation: blink 4.6s infinite; }
    .eyes circle { transform-box: fill-box; transform-origin: center; animation: lid 4.6s infinite; }
    .pet  { animation: bob 3.4s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }
    .zzz  { animation: doze 3.6s ease-in-out infinite; }
    @keyframes blink { 0%,92%,100% { opacity: 1 } 96% { opacity: .15 } }
    @keyframes lid   { 0%,92%,100% { transform: scaleY(1) } 96% { transform: scaleY(.15) } }
    @keyframes bob   { 0%,100% { transform: translateY(0) } 50% { transform: translateY(-3px) } }
    @keyframes doze  { 0%,100% { opacity: .35 } 50% { opacity: .9 } }
  </style>

  <rect x="1" y="1" width="518" height="286" rx="20" fill="${DARK}" stroke="#30363d" stroke-width="2"/>

  <!-- device -->
  <rect x="12" y="12" width="248" height="264" rx="20" fill="#161b22" stroke="#30363d" stroke-width="2"/>
  <rect x="28" y="28" width="216" height="192" rx="10" fill="#0f1a13" stroke="#26352b" stroke-width="1.5"/>
  <g opacity=".14" stroke="#2ea043" stroke-width=".6">
    ${[...Array(11)].map((_, i) => `<line x1="28" y1="${28 + (i + 1) * 16}" x2="244" y2="${28 + (i + 1) * 16}"/>`).join("")}
    ${[...Array(13)].map((_, i) => `<line x1="${28 + (i + 1) * 15.4}" y1="28" x2="${28 + (i + 1) * 15.4}" y2="220"/>`).join("")}
  </g>
  <g ${sleeping ? 'class="zzz"' : 'class="pet"'}>${pet(index)}</g>
  ${
    sleeping
      ? `<g fill="#8b949e" class="zzz">
          <text x="182" y="72" font-size="10">z</text>
          <text x="192" y="60" font-size="12">z</text>
          <text x="204" y="46" font-size="14">z</text>
        </g>`
      : ""
  }
  ${bowlArt}
  <g fill="#30363d">
    <rect x="38" y="248" width="34" height="8" rx="4"/>
    <rect x="52" y="234" width="8" height="34" rx="4"/>
    <circle cx="196" cy="250" r="8"/>
    <circle cx="220" cy="250" r="8" fill="${sleeping ? "#30363d" : SHADE}"/>
  </g>

  <!-- readout -->
  <text x="280" y="40" fill="#8b949e" font-size="11" letter-spacing="2.4">STAR TAMAGOTCHI</text>
  <text x="280" y="74" fill="#e6edf3" font-size="26" font-weight="700" letter-spacing="1">${stage.name}</text>
  ${star(291, 100, 10, 4.6)}
  <text x="308" y="109" fill="${GOLD}" font-size="22" font-weight="700">${count}</text>
  <text x="280" y="124" fill="#6e7681" font-size="10">stars on this repo · each star feeds it</text>
  <text x="280" y="148" fill="#8b949e" font-size="11">growth</text>
  <rect x="280" y="154" width="228" height="10" rx="5" fill="#21262d"/>
  ${barWidth > 0 ? `<rect x="280" y="154" width="${barWidth}" height="10" rx="5" fill="${BODY}"/>` : ""}
  <text x="280" y="182" fill="#8b949e" font-size="11">hunger · ${mood}</text>
  <text x="508" y="182" fill="${hc}" font-size="11" text-anchor="end">${hunger}%</text>
  <rect x="280" y="188" width="228" height="10" rx="5" fill="#21262d"/>
  ${hungerBar > 0 ? `<rect x="280" y="188" width="${hungerBar}" height="10" rx="5" fill="${hc}"/>` : ""}
  <text x="280" y="220" fill="${sleeping ? "#8b949e" : BODY}" font-size="12">${sleeping ? (sleepReason === "night" ? "● sleeping · back after 07:00" : "● napping · back in a little while") : "● awake"}</text>
  <text x="280" y="240" fill="#8b949e" font-size="10">played ${plays}/${PLAYS_PER_DAY} today${bowl > 0 ? ` · bowl: ${bowl}★` : ""}</text>
  ${star(287, 258, 6, 2.7, "#6e7681")}
  <text x="302" y="262" fill="#8b949e" font-size="11">${hint}</text>
</svg>
`;
}

// ---- tick ------------------------------------------------------------------

const now = Date.now();
const state = loadState();
state.plays.date === localDay() || (state.plays = { date: localDay(), count: 0 });
const before = JSON.stringify(state);

// Slow hunger decay: one point every DECAY_MS, never above full-on starving.
let next = Date.parse(state.nextDecayAt);
if (!Number.isFinite(next)) next = now + DECAY_MS;
while (next <= now) {
  if (state.hunger < MAX_HUNGER) state.hunger += 1;
  next += DECAY_MS;
}
state.nextDecayAt = new Date(next).toISOString();

function sleepState() {
  const napUntil = state.napUntil ? Date.parse(state.napUntil) : 0;
  if (Number.isFinite(napUntil) && napUntil > now) return { sleeping: true, reason: "fatigue" };
  const hour = localHour();
  if (hour >= NIGHT_START || hour < NIGHT_END) return { sleeping: true, reason: "night" };
  return { sleeping: false, reason: null };
}

// A waking pet eats whatever went into the bowl overnight.
const sleep = sleepState();
if (state.sleeping && !sleep.sleeping && state.bowl > 0) {
  state.hunger = clamp(state.hunger - FEED_POINTS * state.bowl, 0, MAX_HUNGER);
  state.bowl = 0;
}

let count;
try {
  count = await stars();
} catch (err) {
  // Keep the last committed card instead of wiping it out during a bad API day.
  try {
    readFileSync(OUT);
    console.warn(`Could not read stars (${err.message}); leaving ${OUT} untouched.`);
    process.exit(0);
  } catch {
    throw err;
  }
}

// Food is only a new star on this repo. While asleep it waits in the bowl.
if (state.lastStars === null) {
  state.lastStars = count; // first run: don't feed it every star it already has
} else if (count > state.lastStars) {
  const fresh = count - state.lastStars;
  state.lastStars = count;
  if (sleep.sleeping) state.bowl += fresh;
  else state.hunger = clamp(state.hunger - FEED_POINTS * fresh, 0, MAX_HUNGER);
} else if (count < state.lastStars) {
  state.lastStars = count; // someone unstarred; nothing to feed
}

// Anyone can play with it by commenting "/play".
const event = readEvent();
const comment = event?.comment?.body
  ? {
      body: event.comment.body,
      user: event.comment.user?.login ?? "someone",
      issue: event.issue?.number,
    }
  : null;
const wantsPlay = comment
  ? /(^|\s)\/play\b/i.test(comment.body)
  : process.env.TAMAGOTCHI_ACTION === "play";

const stageName = STAGES.reduce((s, cur) => (count >= cur.at ? cur : s), STAGES[0]).name;
let notice = null;

if (wantsPlay) {
  if (sleep.sleeping) {
    notice = `${stageName} is ${sleep.reason === "night" ? "asleep for the night" : "napping"} — it can't play right now. It wakes up on its own${
      sleep.reason === "night" ? " after 07:00" : " in a little while"
    }.${state.bowl > 0 ? ` Its bowl already has ${state.bowl}★ waiting.` : ""}`;
  } else if (state.plays.count >= PLAYS_PER_DAY) {
    // Not allowed a 4th time today, and the attempt wears it out.
    state.napUntil = new Date(now + NAP_MS).toISOString();
    notice = `${stageName} already played ${PLAYS_PER_DAY} times today and is worn out. That last try tuckered it right out — it's napping now. Try again tomorrow.`;
  } else {
    state.plays.count += 1;
    state.hunger = clamp(state.hunger + PLAY_HUNGER, 0, MAX_HUNGER);
    notice = `${comment?.user ?? "You"} played with ${stageName}! It had fun and worked up a little appetite (${state.plays.count}/${PLAYS_PER_DAY} plays today).`;
  }
}

const finalSleep = sleepState();
state.sleeping = finalSleep.sleeping;

if (JSON.stringify(state) !== before || !existsSync(STATE)) {
  writeFileSync(STATE, `${JSON.stringify(state, null, 2)}\n`);
}

writeFileSync(
  OUT,
  render({
    stars: count,
    hunger: state.hunger,
    sleeping: finalSleep.sleeping,
    sleepReason: finalSleep.reason,
    plays: state.plays.count,
    bowl: state.bowl,
  }),
);

console.log(
  `Rendered ${OUT} — ${count} star${count === 1 ? "" : "s"}, hunger ${state.hunger}%, ${
    finalSleep.sleeping ? "sleeping" : "awake"
  }, ${state.plays.count}/${PLAYS_PER_DAY} plays today${state.bowl > 0 ? `, bowl ${state.bowl}` : ""}.`,
);

if (notice && comment) await replyToComment(comment.issue, notice);
