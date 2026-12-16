/** Independent hand cohort: constant proven OFF, known occupancy and satisfaction.
 * Source contracts: spec/profiles/openfdd-schedule-runtime-pg17.12-source-v1/*.json.
 * Every physical interval is 300s, final hold zero. No starts or short events.
 * All four predicates are false and every interval counts. SCHED-247 has >24h
 * proof at 2k/100k and returns assessed with all time proven OFF.
 */
export const scheduleIds = [
  "sched-1",
  "sched-247",
  "sched-motor-offhrs",
  "short-cycle",
];
export function scheduleCohort(slug: string, count: number, revision = 0) {
  const timestampUtc = Array.from({ length: count }, (_, i) =>
    new Date(Date.UTC(2026, 0, 1) + (i + revision) * 300000)
      .toISOString()
      .replace("Z", "000Z"),
  );
  const zeros = Array(count).fill(0) as number[];
  const hours = ((count - 1) * 300) / 3600;
  const summary = {
    fault_hours: 0,
    covered_hours: hours,
    fault_pct: 0,
    ...(slug === "sched-247"
      ? {
          window_hours: hours,
          proven_on_hours: 0,
          proven_off_hours: hours,
          unknown_hours: 0,
          assessment: "assessed",
        }
      : {}),
    ...(slug === "short-cycle" ? { assessment: "assessed" } : {}),
  };
  return {
    ruleId: "openfdd." + slug,
    request: {
      profile: "openfdd-schedule-runtime-pg17.12-source-v1",
      ruleId: slug.toUpperCase(),
      equipment: {
        id: "hand-cohort-" + revision,
        kind: "ahu",
        siteId: "hand-site",
        bindingWitness: "synthetic hand cohort; no physical binding approval",
      },
      timestampsUtc: timestampUtc,
      columns:
        slug === "short-cycle"
          ? { boiler_operating_status: zeros }
          : {
              supply_fan_operating_status: zeros,
              ...(slug === "sched-247"
                ? {}
                : { occupancy_status: Array(count).fill(1) }),
              ...(slug === "sched-1"
                ? { zone_air_temperature: Array(count).fill(22) }
                : {}),
              ...(slug === "sched-motor-offhrs"
                ? { zone_satisfied_fraction: Array(count).fill(100) }
                : {}),
            },
      params: {},
      pollSeconds: 300,
    },
    expected: {
      summary,
      trace: {
        timestampUtc,
        raw: Array(count).fill(false),
        confirmed: Array(count).fill(false),
        heldSeconds: zeros.map((_, i) => (i === count - 1 ? 0 : 300)),
        countedSeconds: zeros.map((_, i) => (i === count - 1 ? 0 : 300)),
      },
    },
  };
}
