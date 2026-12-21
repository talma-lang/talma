// str_ops -- Rust peer (talma_s1 strings workload).
//
// Per iteration: clone the 16-byte base buffer, fold its bytes, clone the
// literal bytes, fold them, and drop both owned Vec<u8>. h = (h*31 + byte)
// & 65535. Output "<total-bytes> <h>\n". Size is argv[1]; built at -O.
use std::env;

fn fold(buf: &[u8], mut h: u64) -> u64 {
    for &b in buf {
        h = (h * 31 + b as u64) & 65535;
    }
    h
}

fn main() {
    let n: u64 = env::args()
        .nth(1)
        .and_then(|s| s.parse().ok())
        .unwrap_or(20_000);
    let mut base: Vec<u8> = Vec::with_capacity(16);
    for i in 0..16u64 {
        base.push((((i * 37) + 11) & 255) as u8);
    }
    let mut h: u64 = 0;
    for _ in 0..n {
        let s1 = base.clone();
        h = fold(&s1, h);
        let s2 = b"talma-s1".to_vec();
        h = fold(&s2, h);
    }
    println!("{} {}", n * 24, h);
}
