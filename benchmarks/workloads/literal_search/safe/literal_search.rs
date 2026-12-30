#![forbid(unsafe_code)]
// literal_search -- safe Rust peer.
//
// Buffer byte i is ((i * 37) + 11) & 255. The literal "needle" is written
// at offsets 123 + 4096*k while the full literal fits. A naive byte search
// over offsets 0..n-6 counts matches, records the first offset, and sums
// all match offsets. Comparisons are byte-explicit with bounds checks.

use std::env;

fn main() {
    let n: usize = env::args()
        .nth(1)
        .and_then(|s| s.parse().ok())
        .unwrap_or(0);
    if n < 6 {
        std::process::exit(2);
    }
    let mut buf: Vec<u8> = vec![0; n];
    for (i, b) in buf.iter_mut().enumerate() {
        *b = ((((i as u64) * 37) + 11) & 255) as u8;
    }
    let mut p = 123usize;
    while p + 6 <= n {
        buf[p] = 110;
        buf[p + 1] = 101;
        buf[p + 2] = 101;
        buf[p + 3] = 100;
        buf[p + 4] = 108;
        buf[p + 5] = 101;
        p += 4096;
    }

    let mut matches: u64 = 0;
    let mut first: i64 = -1;
    let mut sumpos: u64 = 0;
    let mut off = 0usize;
    while off + 6 <= n {
        let hit = buf[off] == 110
            && buf[off + 1] == 101
            && buf[off + 2] == 101
            && buf[off + 3] == 100
            && buf[off + 4] == 108
            && buf[off + 5] == 101;
        if hit {
            if first < 0 {
                first = off as i64;
            }
            matches += 1;
            sumpos += off as u64;
        }
        off += 1;
    }
    println!("{} {} {} {}", n, matches, first, sumpos);
}
