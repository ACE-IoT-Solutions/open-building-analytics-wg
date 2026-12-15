/** Frozen literal/RLE projections only; never compute a condition's expected outcome. */
import { readdirSync, readFileSync } from "node:fs";
import { resolve } from "node:path";
import {
  exactJson,
  exampleFrame,
  requestJson,
} from "../src/lib/aircx/transport";
const root = resolve("../rules/aircx");
export const c6Cards = readdirSync(root)
  .sort()
  .map((name) =>
    JSON.parse(readFileSync(resolve(root, name, "card.yaml"), "utf8")),
  );
export function c6Cases() {
  return c6Cards.flatMap((card) =>
    readdirSync(resolve(root, card.id.slice(6), "vectors"))
      .sort()
      .map((id) => {
        const folder = resolve(root, card.id.slice(6), "vectors", id);
        const definition = JSON.parse(
          readFileSync(resolve(folder, "case.json"), "utf8"),
        );
        const literal = JSON.parse(
          readFileSync(resolve(folder, "expected.json"), "utf8"),
        );
        const frame = exampleFrame(definition.input);
        let observationIndex = 0;
        const expected =
          literal.encoding === "rle-observations"
            ? {
                ...literal.envelope,
                observationEligibility: literal.observationBlocks.flatMap(
                  (block: { repeat: number; value: unknown }) =>
                    Array.from({ length: block.repeat }, () => {
                      const timestampMicros =
                        frame.rows[observationIndex++].epochMicroseconds;
                      if (typeof timestampMicros !== "string")
                        throw new Error(
                          "Frozen expected clocks require original microsecond strings.",
                        );
                      return { ...(block.value as object), timestampMicros };
                    }),
                ),
              }
            : literal;
        return {
          id,
          conditionId: card.id,
          definition,
          expected,
          requestJson: requestJson(
            exactJson(frame),
            exactJson(definition.binding),
            exactJson(definition.parameters),
          ),
        };
      }),
  );
}
