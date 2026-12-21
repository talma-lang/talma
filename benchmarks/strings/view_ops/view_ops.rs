// view_ops -- Rust peer (talma_s2 view workload).
// Fill base, copy to a Vec<u8> String-equivalent, take slice &str[2..n-2]
// without copying, fold bytes, print "<folded-bytes> <hash>\n". Built at -O.
use std::env;

fn main() {
    let n: usize = env::args()
        .nth(1)
        .and_then(|s| s.parse().ok())
        .unwrap_or(200_000);
    let mut base: Vec<u8> = Vec::with_capacity(n);
    for i in 0..n {
        base.push((((i as u64) * 37 + 11) & 255) as u8);
    }
    let owned = base.clone();
    let view: &[u8] = &owned[2..n - 2];
    let mut h: u64 = 0;
    for &b in view {
        h = (h * 31 + b as u64) & 65535;
    }
    println!("{} {}", view.len(), h);
}
