// literal_search -- Rust peer.
//
// Buffer byte i is ((i * 37) + 11) & 255. The literal "needle" is written
// at offsets 123 + 4096*k while the full literal fits. A naive byte search
// over offsets 0..n-6 counts matches, records the first offset, and sums
// all match offsets. The scan compares byte 0 first and returns on the first
// mismatch, matching the C and Talma peers.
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
    for (i, b) in buf.iter_mut().enumerate() {
        *b = ((((i as u64) * 37) + 11) & 255) as u8;
    }
    let mut p = 123usize;
    while p + 6 <= n {
        // Overlay loop keeps the same bounds invariant as the C and Talma
        // peers: p + 6 <= n, so the six stores are in bounds.
        unsafe {
            let q = buf.as_mut_ptr().add(p);
            *q = 110;
            *q.add(1) = 101;
            *q.add(2) = 101;
            *q.add(3) = 100;
            *q.add(4) = 108;
            *q.add(5) = 101;
        }
        p += 4096;
    }

    let mut matches: u64 = 0;
    let mut first: i64 = -1;
    let mut sumpos: u64 = 0;
    let mut off = 0usize;
    while off + 6 <= n {
        // The loop invariant off + 6 <= n keeps all six reads in bounds, so
        // the scan matches the C and Talma short-circuit byte comparison.
        let q = unsafe { buf.as_ptr().add(off) };
        let hit = unsafe {
            *q == 110
                && *q.add(1) == 101
                && *q.add(2) == 101
                && *q.add(3) == 100
                && *q.add(4) == 108
                && *q.add(5) == 101
        };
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
