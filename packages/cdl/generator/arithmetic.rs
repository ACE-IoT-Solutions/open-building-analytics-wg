//! Domain guards lower to standard blocks because the published executor rejects nonfinite outputs.
use crate::graph::Graph;
pub fn binary(g: &mut Graph, op: &str, a: &str, b: &str) -> (String, String) {
    let zero = g.c(0.);
    let one = g.c(1.);
    let max = g.c(f64::MAX);
    let aa = g.unary("Reals.Abs", a, &[]);
    let bb = g.unary("Reals.Abs", b, &[]);
    let safe = match op {
        "add" | "sub" => {
            let two = g.c(2.);
            let ah = g.bin("Reals.Divide", a, &two);
            let bh = g.bin("Reals.Divide", b, &two);
            let half = g.bin(
                if op == "add" {
                    "Reals.Add"
                } else {
                    "Reals.Subtract"
                },
                &ah,
                &bh,
            );
            let magnitude = g.unary("Reals.Abs", &half, &[]);
            let bound = g.c(f64::MAX / 2.);
            g.le(&magnitude, &bound)
        }
        "mul" => {
            let large = g.ge(&bb, &one);
            let denominator = g.switch(&bb, &large, &one);
            let limit = g.bin("Reals.Divide", &max, &denominator);
            g.le(&aa, &limit)
        }
        "div" => {
            let positive = g.gt(&bb, &zero);
            let small = g.lt(&bb, &one);
            let multiplier = g.switch(&bb, &small, &one);
            let limit = g.bin("Reals.Multiply", &max, &multiplier);
            let bound = g.le(&aa, &limit);
            g.and(&positive, &bound)
        }
        _ => g.bc(true),
    };
    let left = g.switch(a, &safe, &zero);
    let right = g.switch(b, &safe, if op == "div" { &one } else { &zero });
    let kind = match op {
        "add" => "Reals.Add",
        "sub" => "Reals.Subtract",
        "mul" => "Reals.Multiply",
        "div" => "Reals.Divide",
        _ => unreachable!(),
    };
    (g.bin(kind, &left, &right), safe)
}
pub fn sqrt(g: &mut Graph, a: &str) -> (String, String) {
    let zero = g.c(0.);
    let safe = g.ge(a, &zero);
    let input = g.switch(a, &safe, &zero);
    (g.unary("Reals.Sqrt", &input, &[]), safe)
}
