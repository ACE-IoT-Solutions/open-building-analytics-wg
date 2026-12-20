/* Set the surface before first paint. No network or storage beyond preferences. */
(() => {
  let choice = "system";
  try {
    choice = localStorage.getItem("oba-theme") || "system";
  } catch {
    /* Private browsing. */
  }
  const explicit = choice === "light" || choice === "dark";
  document.documentElement.dataset.aceTheme = explicit
    ? choice
    : matchMedia("(prefers-color-scheme: dark)").matches
      ? "dark"
      : "light";
})();
