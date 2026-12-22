const paths = {
  person: "M16 8a4 4 0 1 1-8 0 4 4 0 1 1 8 0M4 21v-2a8 5 0 0 1 16 0v2",
  grid: "M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z",
  room: "M3 10 12 3l9 7M5 9v12h14V9M10 21v-7h4v7",
  music: "M9 17V6l11-3v12M9 17a3.5 3 0 1 1-7 1 3.5 3 0 0 1 7-1M20 15a3.5 3 0 1 1-7 1 3.5 3 0 0 1 7-1",
  mark: "M2 2h20v20H2zM2 12h4V6h6V2m0 20v-4h6v-6h4M2 16h6v6M16 2v6h6M8 12l4-4 4 4-4 4z",
  menu: "M3 6h18M3 12h18M3 18h18",
  play: "M6 4v16l13-8z",
  history: "M3 4v6h6M3 10a9.2 9.2 0 1 1 1.2 7M12 7v6l4 2",
  copy: "M8 8h12v13H8zM16 5V3H4v13h1",
  book: "M12 6C8 3 5 4 2 4v15c3 0 6-1 10 2 4-3 7-2 10-2V4c-3 0-6-1-10 2v15",
  refresh: "M20.5 10A8.5 8.5 0 1 0 20 16M21 4v6h-6",
  previous: "m15 6-6 6 6 6",
  next: "m9 6 6 6-6 6",
  expand: "M9 4H4v5m11-5h5v5M4 15v5h5m11-5v5h-5",
  image: "M3 4h18v16H3zM3 17l6-6 4 4 2-2 6 6M16 9a1 1 0 1 0 0-2 1 1 0 1 0 0 2",
  dialogue: "M3 4h18v13H9l-5 4v-4H3zM7 9h10m-10 4h6",
  video: "M3 5h12v14H3zM15 10l6-4v12l-6-4",
  audio: "M3 10v4m4-8v12m5-16v20m5-16v12m4-8v4",
  panel: "M3 4h18v16H3zM8 4v16m4-11h5m-5 5h3",
  close: "M6 6l12 12M6 18 18 6",
  tick: "m4 12 5 5L20 6",
  retake: "M9 5 3 11l6 6M4 11h10c5 0 7 3 7 8",
  search: "M16 16l5 5M18 10.5a7.5 7.5 0 1 0-15 0 7.5 7.5 0 1 0 15 0",
};
export function Icon({ name, size = 16 }: { name: keyof typeof paths; size?: number }): JSX.Element {
  return <svg aria-hidden="true" width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round">
    <path d={paths[name]} />
  </svg>;
}
