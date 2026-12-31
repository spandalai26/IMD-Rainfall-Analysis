/**
 * IMD Rainfall Analysis — State Registry
 *
 * Add each new state report to `window.IMD_STATES` below.
 * The landing page (index.html) reads this list to render:
 *   - State report cards (single featured layout when 1 state, 2-column grid when 2+)
 *   - Region filter, live search, and sorting
 *   - Cross-state comparison table
 *
 * `build_state.py` automatically prints and cross-checks `gridCells`,
 * `monsoonChangePct`, `monsoonSig`, `wetSpell`, and `tempChangeC` (day-weighted
 * annual mean temperature change, 1951–80 → 1996–2025) against each state's
 * computed JSON so catalog figures stay consistent across states.
 *
 * Regions: "South" | "West" | "North" | "Central" | "East" | "North-East"
 * Status:  "published" (links to href) | "planned" (listed in upcoming section)
 *
 * Optional `outline`:
 *   Simplified SVG silhouette `{ viewBox: "0 0 W H", path: "M..." }` derived from
 *   `analysis/<slug>_outline.json`. If omitted, the card renders cleanly without one.
 */
window.IMD_STATES = [
  {
    slug: "Kerala",
    name: "Kerala",
    region: "South",
    status: "published",
    href: "Kerala/",
    rainPeriod: "1901–2025",
    tempPeriod: "1951–2025",
    published: "2026-11-03",
    updated: "2026-12-31",
    gridCells: 64,
    headline: "Kerala's monsoon is breaking into shorter spells",
    summary:
      "Across 125 years of daily data, Kerala's south-west monsoon has lost about a tenth of its rain, and its long unbroken wet spells have shrunk by more than a quarter. Every season is warmer, with days warming faster than nights.",
    monsoonChangePct: -11,
    monsoonChangeLabel: "−11%",
    monsoonSig: true,
    rainDetail: "1,886 → 1,679 mm per SW monsoon (−22 mm/decade, significant)",
    wetSpell: "39 → 28 days",
    wetSpellChangePct: -28,
    wetSpellChangeLabel: "−28%",
    wetSpellSig: true,
    wetSpellDetail: "Longest unbroken monsoon wet run fell from 39 to 28 days per cell",
    tempChangeC: 0.65,
    tempChangeLabel: "+0.65°C",
    tempDetail: "Every season warmer; monsoon daytime highs up +0.9°C, twice as fast as nights",
    stats: [
      { value: "−11%", label: "SW monsoon rain", tone: "dry" },
      { value: "39 → 28", label: "Longest wet spell (days)", tone: "dry" },
      { value: "+0.9°C", label: "Monsoon daytime max", tone: "warm" },
    ],
    outline: {
      viewBox: "0 0 72.5 116.0",
      path: "M10.7,8.0L11.2,9.5L11.8,10.4L13.3,10.2L14.0,11.4L15.4,12.6L17.1,11.9L17.4,12.7L17.7,14.1L18.9,15.3L19.7,15.7L20.0,18.0L22.9,20.9L25.6,23.5L28.8,23.9L30.2,26.7L36.6,28.6L39.3,29.8L42.3,31.0L43.0,33.6L40.7,34.8L38.3,35.2L38.6,37.5L40.7,37.5L43.3,39.2L45.3,40.5L43.2,42.6L43.6,43.2L48.8,42.5L48.7,44.5L50.4,46.9L49.1,47.0L50.5,50.3L53.1,52.1L52.7,55.9L51.8,56.8L51.4,61.3L52.5,63.5L55.0,65.2L58.0,63.0L61.2,64.2L61.4,66.0L59.9,68.1L60.8,71.1L60.3,73.5L60.3,74.8L59.9,76.8L61.3,79.6L63.1,79.7L64.5,81.0L62.6,84.8L61.6,87.5L60.0,90.1L59.7,93.3L61.1,95.1L60.1,97.2L59.1,98.0L60.8,101.1L60.1,103.1L59.1,106.0L59.2,106.5L58.6,107.1L57.5,108.0L45.3,94.4L38.0,70.1L26.4,38.4L22.9,32.5L21.0,30.7L18.0,27.8L15.4,25.5L9.9,13.3L10.0,13.5L9.6,12.2L9.8,11.6L8.8,10.2L9.4,8.3L10.7,8.0Z",
    },
  },
  {
    slug: "HimachalPradesh",
    name: "Himachal Pradesh",
    region: "North",
    status: "published",
    href: "HimachalPradesh/",
    rainPeriod: "1901–2025",
    tempPeriod: "1951–2025",
    published: "2026-11-28",
    updated: "2026-12-31",
    gridCells: 95,
    headline: "Himachal's winters are losing their frost, and its monsoon has dried",
    summary:
      "South-west monsoon rainfall has fallen 13% and heavy-rain days 19% since 1901–1950. Winter precipitation looks flat over the full century but wet spells have shortened since 1951—while winter nights have warmed and frost days on the 1° grid have dropped 42%.",
    monsoonChangePct: -13,
    monsoonChangeLabel: "−13%",
    monsoonSig: true,
    rainDetail: "816 → 709 mm per SW monsoon; heavy-rain days down 19%",
    wetSpell: "15 → 13 days",
    wetSpellChangePct: -14,
    wetSpellChangeLabel: "−14%",
    wetSpellSig: true,
    wetSpellDetail: "Longest monsoon wet spell shortened from 15 to 13 days (faster since 1951)",
    tempChangeC: 0.37,
    tempChangeLabel: "+0.37°C",
    tempDetail: "Warming concentrated at night: winter mins +0.6°C, frost days down 42%",
    stats: [
      { value: "−13%", label: "SW monsoon rain", tone: "dry" },
      { value: "−42%", label: "Winter frost days (1° grid)", tone: "warm" },
      { value: "+0.6°C", label: "Winter night-time min", tone: "warm" },
    ],
    outline: {
      viewBox: "0 0 117.2 116.0",
      path: "M42.9,8.0L44.3,11.3L46.5,12.7L50.1,17.1L54.5,19.7L57.2,21.5L59.9,23.0L61.6,20.8L67.5,18.7L69.9,17.2L73.6,20.1L75.3,22.7L77.3,24.9L79.3,31.2L80.8,29.5L82.6,28.6L84.3,28.0L88.6,26.8L90.8,25.1L91.3,29.9L88.0,34.0L91.1,33.2L92.8,35.7L93.5,39.4L92.8,43.1L97.3,44.0L97.4,47.4L101.4,51.4L100.2,58.9L100.8,60.7L102.8,62.5L100.6,68.5L101.9,69.4L102.7,72.6L104.3,75.1L109.2,82.6L104.0,81.4L98.9,79.8L93.6,79.5L91.5,77.9L88.6,76.5L84.1,78.5L80.6,80.1L78.4,80.3L75.0,83.7L74.5,86.3L74.3,88.2L71.8,88.0L73.6,89.2L72.1,90.7L70.4,94.6L71.8,97.5L73.2,99.8L72.6,101.8L74.0,102.8L67.1,106.5L65.1,105.8L62.4,107.2L63.4,105.2L60.3,105.3L55.5,103.1L53.3,101.6L54.6,97.4L50.4,95.5L50.0,93.0L47.2,90.1L44.6,90.2L43.2,89.8L38.5,86.4L39.0,82.7L37.9,80.1L37.6,79.0L37.4,76.7L36.3,76.6L34.3,75.7L33.7,75.8L31.1,72.0L30.4,74.2L29.2,75.3L24.4,73.8L18.1,57.9L17.3,53.3L8.0,48.7L9.2,45.1L12.7,42.0L18.5,36.8L18.2,29.1L17.9,25.1L15.6,18.9L20.1,20.1L23.3,16.5L28.7,13.1L34.4,10.4L37.8,9.5L42.2,10.4L42.9,8.0Z",
    },
  },
];
