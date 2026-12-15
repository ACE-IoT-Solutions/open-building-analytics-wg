export interface LessonFigureData {
  kind: string;
  caption: string;
  alt: string;
  roles: string[];
  nodes?: { id: string; label: string; column: number; lane: number }[];
  edges?: { fromId: string; toId: string; label: string }[];
  chart?: {
    unit: string;
    min: number;
    max: number;
    center: number;
    lower: number;
    upper: number;
    points: { label: string; value: number }[];
  };
}
/** Frozen hand arrays only; an arbitrary CUSUM evaluator is not implemented in the portal. */
export interface CusumHandFigure extends LessonFigureData {
  error: number[];
  z: number[];
  S: number[];
  T: number[];
  presets: { id: string; label: string; hPlus: number; raw: boolean[] }[];
}
export interface LessonSection {
  id: string;
  heading: string;
  body: string[];
  sourceRefs?: { id: string; locator: string }[];
  figure?: LessonFigureData;
  workedExample?: { prompt: string; reasoning: string[]; answer: string };
  demo?: { ruleId: string; instruction: string };
  observationFixture?: "lbnl-fpu-fault-free";
}
export interface Lesson {
  id: string;
  revision: number;
  status: string;
  title: string;
  summary: string;
  sources: string[];
  sections: LessonSection[];
  unavailableRules?: string[];
  nativeRules?: string[];
}
// Small authored lesson texts load with the index; large rule examples stay lazy.
const modules = import.meta.glob<Lesson>("../data/lessons/*.json", {
  eager: true,
  import: "default",
});
const order = [
  "screening",
  "air-handler",
  "rule-anatomy",
  "sensor-error",
  "g36-system",
  "time",
  "economizers",
  "terminal-units",
  "cusum",
  "plants",
  "aircx-completed-windows",
  "sensor-validation",
  "data-bindings",
  "alarm-fatigue",
  "six-languages",
  "tuning-quality",
];
export const lessons = Object.values(modules).sort(
  (a, b) =>
    (order.indexOf(a.id) + 1 || Infinity) -
      (order.indexOf(b.id) + 1 || Infinity) || a.id.localeCompare(b.id),
);
