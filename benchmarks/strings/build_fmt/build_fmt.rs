// String building and formatting -- Rust peer.
//
// For each i in [0, m): append "key=" + decimal i + " sum=" + decimal (i*3)
// + "\n" into a growable Vec, then fold the whole buffer:
// h = (h*31 + byte) & 65535.
//
// Output "<buffer-bytes> <checksum>\n". Record count is argv[1] so one
// binary covers the scaling runs.
//
// This peer uses Vec<u8> and a hand-written decimal append rather than
// format!, so the comparison isolates append-plus-format arithmetic and
// does not also measure core::fmt's machinery. A format!-based alternate is
// not used because it would measure a different operation than the Talma
// and C peers perform.
//
// Built at -O, matching the existing matrix practice.

use std::env;

fn app_num(buf: &mut Vec<u8>, mut n: u64) {
    if n == 0 {
        buf.push(b'0');
        return;
    }
    let mut tmp = [0u8; 24];
    let mut len = 0;
    while n > 0 {
        tmp[len] = b'0' + (n % 10) as u8;
        len += 1;
        n /= 10;
    }
    while len > 0 {
        len -= 1;
        buf.push(tmp[len]);
    }
}

fn main() {
    let m: u64 = env::args()
        .nth(1)
        .and_then(|s| s.parse().ok())
        .unwrap_or(200_000);

    let mut buf: Vec<u8> = Vec::with_capacity((m as usize) * 40 + 64);
    for i in 0..m {
        buf.extend_from_slice(b"key=");
        app_num(&mut buf, i);
        buf.extend_from_slice(b" sum=");
        app_num(&mut buf, i * 3);
        buf.push(b'\n');
    }

    let mut h: u64 = 0;
    for &b in &buf {
        h = ((h * 31) + (b as u64)) & 65535;
    }

    println!("{} {}", buf.len(), h);
}
