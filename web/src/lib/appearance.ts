export type ThemeChoice = "system" | "light" | "dark";
export function themeChoice(value: string | null): ThemeChoice {
  return value === "light" || value === "dark" ? value : "system";
}
export function resolvedTheme(choice: ThemeChoice, systemDark: boolean) {
  return choice === "system" ? (systemDark ? "dark" : "light") : choice;
}
export function readPreference(key: string, fallback: string): string {
  try {
    return localStorage.getItem(key) ?? fallback;
  } catch {
    return fallback;
  }
}
export function savePreference(key: string, value: string) {
  try {
    localStorage.setItem(key, value);
  } catch {
    /* Session preferences still work. */
  }
}
