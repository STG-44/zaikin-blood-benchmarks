use std::{hint::black_box, time::Instant};

#[derive(Clone, Copy)]
struct Vec3(f32, f32, f32);

fn det2(a: f32, b: f32, c: f32, d: f32) -> f32 {
    (f64::from(a) * f64::from(d) - f64::from(b) * f64::from(c)) as f32
}

impl Vec3 {
    fn cross(self, other: Self) -> Self {
        Self(
            det2(self.1, self.2, other.1, other.2),
            det2(self.2, self.0, other.2, other.0),
            det2(self.0, self.1, other.0, other.1),
        )
    }
}

fn point(i: usize) -> Vec3 {
    Vec3(
        ((i * 17 + 11) % 251) as f32 - 125.0,
        ((i * 19 + 23) % 239) as f32 - 119.0,
        ((i * 29 + 7) % 233) as f32 - 116.0,
    )
}

fn oriented() -> usize {
    let mut correct = 0;
    for k in 8192..9216 {
        let n = k as f32;
        let a = Vec3(n + 1.0, n, 0.0);
        let b = Vec3(n + 2.0, n + 1.0, 0.0);
        if a.cross(b).2 == 1.0 {
            correct += 1;
        }
    }
    correct
}

fn main() {
    let points: Vec<Vec3> = (0..32768).map(point).collect();
    let mut sum = 0.0_f64;
    let start = Instant::now();
    for pass in 1..257 {
        for i in 0..32768 {
            let c = points[i].cross(points[(i + pass) & 32767]);
            sum += f64::from(c.0) + f64::from(c.1) * 3.0 + f64::from(c.2) * 7.0;
        }
    }
    let bits = black_box(sum.to_bits());
    let elapsed = start.elapsed().as_nanos();
    println!("{bits} {elapsed} {}", oriented());
}
