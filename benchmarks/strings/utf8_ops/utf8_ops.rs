// utf8_ops -- Rust peer (talma_s3 validation + scalar iteration workload).
use std::env;

fn main() {
    let n: usize = env::args()
        .nth(1)
        .and_then(|s| s.parse().ok())
        .unwrap_or(200_000);
    let pat: [u8; 10] = [65, 195, 169, 226, 130, 172, 240, 159, 152, 128];
    let mut base: Vec<u8> = Vec::with_capacity(n);
    for i in 0..n { base.push(pat[i % 10]); }
    let owned = base.clone();
    let text = match std::str::from_utf8(&owned) {
        Ok(t) => t,
        Err(_) => std::process::exit(1),
    };
    let mut cnt: u64 = 0;
    let mut h: u64 = 0;
    for ch in text.chars() {
        cnt += 1;
        h = (h * 31 + (ch as u32 as u64)) & 65535;
    }
    println!("{} {}", cnt, h);
}
