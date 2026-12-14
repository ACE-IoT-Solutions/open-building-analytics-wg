export interface LessonSection {
  id: string;
  heading: string;
  body: string[];
  figure?: { kind: string; caption: string; alt: string; roles: string[] };
  workedExample?: { prompt: string; reasoning: string[]; answer: string };
  demo?: { ruleId: string; instruction: string };
}
export interface Lesson {
  id: string;
  revision: number;
  status: string;
  title: string;
  summary: string;
  sources: string[];
  sections: LessonSection[];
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
];
export const lessons = Object.values(modules).sort(
  (a, b) => order.indexOf(a.id) - order.indexOf(b.id),
);
