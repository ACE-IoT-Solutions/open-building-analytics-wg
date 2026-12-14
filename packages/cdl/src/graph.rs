use cdl_model::*;
const CORE: &str = "http://data.ashrae.org/S231#Buildings.Controls.OBC.CDL.";
pub struct Graph {
    class: BlockClass,
    serial: usize,
}
impl Graph {
    pub fn new(id: &str) -> Self {
        Self {
            class: BlockClass::new(format!("urn:oba:cdl1:{id}"), BlockKind::Composite),
            serial: 0,
        }
    }
    pub fn input(&mut self, name: &str, boolean: bool) -> String {
        self.class.inputs.push(Connector::new(
            name,
            Direction::Input,
            if boolean {
                DataType::Boolean
            } else {
                DataType::Real
            },
        ));
        name.into()
    }
    pub fn block(&mut self, kind: &str, params: &[(&str, Value)]) -> String {
        let n = format!("b{}", self.serial);
        self.serial += 1;
        let mut i = Instance::new(&*n, format!("{CORE}{kind}"));
        for (k, v) in params {
            i.assignments.push(Assignment {
                name: (*k).into(),
                value: v.clone(),
                meta: Meta::default(),
            });
        }
        self.class.body.as_mut().unwrap().instances.push(i);
        n
    }
    pub fn wire(&mut self, a: &str, b: &str) {
        self.class
            .body
            .as_mut()
            .unwrap()
            .connections
            .push(Connection {
                a: Endpoint::parse(a),
                b: Endpoint::parse(b),
                meta: Meta::default(),
            });
    }
    pub fn c(&mut self, x: f64) -> String {
        format!(
            "{}.y",
            self.block("Reals.Sources.Constant", &[("k", Value::Real(x))])
        )
    }
    pub fn parameter(&mut self, name: &str) -> String {
        format!(
            "{}.y",
            self.block(
                "Reals.Sources.Constant",
                &[("k", Value::Expr(format!("rule.{name}")))]
            )
        )
    }
    pub fn bc(&mut self, x: bool) -> String {
        format!(
            "{}.y",
            self.block("Logical.Sources.Constant", &[("k", Value::Boolean(x))])
        )
    }
    pub fn unary(&mut self, k: &str, u: &str, p: &[(&str, Value)]) -> String {
        let b = self.block(k, p);
        self.wire(u, &format!("{b}.u"));
        format!("{b}.y")
    }
    pub fn bin(&mut self, k: &str, a: &str, b: &str) -> String {
        let n = self.block(k, &[]);
        self.wire(a, &format!("{n}.u1"));
        self.wire(b, &format!("{n}.u2"));
        format!("{n}.y")
    }
    pub fn not(&mut self, a: &str) -> String {
        self.unary("Logical.Not", a, &[])
    }
    pub fn and(&mut self, a: &str, b: &str) -> String {
        self.bin("Logical.And", a, b)
    }
    pub fn or(&mut self, a: &str, b: &str) -> String {
        self.bin("Logical.Or", a, b)
    }
    pub fn all(&mut self, a: &[String]) -> String {
        a[1..].iter().fold(a[0].clone(), |v, x| self.and(&v, x))
    }
    pub fn gt(&mut self, a: &str, b: &str) -> String {
        self.bin("Reals.Greater", a, b)
    }
    pub fn lt(&mut self, a: &str, b: &str) -> String {
        self.bin("Reals.Less", a, b)
    }
    pub fn ge(&mut self, a: &str, b: &str) -> String {
        let l = self.lt(a, b);
        self.not(&l)
    }
    pub fn le(&mut self, a: &str, b: &str) -> String {
        let l = self.gt(a, b);
        self.not(&l)
    }
    pub fn switch(&mut self, yes: &str, condition: &str, no: &str) -> String {
        let n = self.block("Reals.Switch", &[]);
        for (p, v) in [("u1", yes), ("u2", condition), ("u3", no)] {
            self.wire(v, &format!("{n}.{p}"));
        }
        format!("{n}.y")
    }
    pub fn real(&mut self, b: &str) -> String {
        self.unary("Conversions.BooleanToReal", b, &[])
    }
    pub fn boolean(&mut self, r: &str) -> String {
        self.unary("Reals.GreaterThreshold", r, &[("t", Value::Real(0.5))])
    }
    pub fn sample(&mut self, u: &str, commit: &str) -> String {
        let b = self.block("Discrete.TriggeredSampler", &[]);
        self.wire(u, &format!("{b}.u"));
        self.wire(commit, &format!("{b}.trigger"));
        format!("{b}.y")
    }
    pub fn sample_bool(&mut self, u: &str, commit: &str) -> String {
        let r = self.real(u);
        let s = self.sample(&r, commit);
        self.boolean(&s)
    }
    pub fn elapsed(&mut self, b: &str) -> String {
        self.unary("Logical.Timer", b, &[("t", Value::Real(0.))])
    }
    pub fn delay(&mut self, u: &str, period: f64) -> String {
        self.unary(
            "Discrete.UnitDelay",
            u,
            &[
                ("samplePeriod", Value::Real(period)),
                ("y_start", Value::Real(0.)),
            ],
        )
    }
    pub fn output(&mut self, name: &str, u: &str, boolean: bool) {
        self.class.outputs.push(Connector::new(
            name,
            Direction::Output,
            if boolean {
                DataType::Boolean
            } else {
                DataType::Real
            },
        ));
        self.wire(u, name);
    }
    pub fn document(self) -> Document {
        let mut library = cxf::core_library();
        let id = self.class.id.clone();
        library.classes.insert(id.clone(), self.class);
        Document {
            library,
            root: Instance::new("rule", id),
        }
    }
}
