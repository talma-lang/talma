// literal_search -- Rust peer.
//
// Buffer byte i is ((i * 37) + 11) & 255. The literal "needle" is written
// at offsets 123 + 4096*k while the full literal fits. A naive byte search
// over offsets 0..n-6 counts matches, records the first offset, and sums
// all match offsets.
//
// Output: "<n> <matches> <first> <sum-positions>\n". Size is argv[1].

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
    for i in 0..n {
        buf[i] = ((((i as u64) * 37) + 11) & 255) as u8;
    }
    let needle = b"needle";
    let mut p = 123usize;
    while p + 6 <= n {
        buf[p..p + 6].copy_from_slice(needle);
        p += 4096;
    }

    let mut matches: u64 = 0;
    let mut first: i64 = -1;
    let mut sumpos: u64 = 0;
    for off in 0..=(n - 6) {
        if &buf[off..off + 6] == needle {
            if first < 0 {
                first = off as i64;
            }
            matches += 1;
            sumpos += off as u64;
        }
    }
    println!("{} {} {} {}", n, matches, first, sumpos);
}
