// format_ops -- Rust peer: scalar and signed integer formatting into a fixed buffer.
use std::env;

fn app_scalar(buf: &mut [u8], mut at: usize, sc: u32) -> usize {
    if sc < 0x80 {
        buf[at] = sc as u8;
        at += 1;
    } else if sc < 0x800 {
        buf[at] = (0xC0 | (sc >> 6)) as u8;
        buf[at + 1] = (0x80 | (sc & 0x3F)) as u8;
        at += 2;
    } else if sc < 0x10000 {
        buf[at] = (0xE0 | (sc >> 12)) as u8;
        buf[at + 1] = (0x80 | ((sc >> 6) & 0x3F)) as u8;
        buf[at + 2] = (0x80 | (sc & 0x3F)) as u8;
        at += 3;
    } else {
        buf[at] = (0xF0 | (sc >> 18)) as u8;
        buf[at + 1] = (0x80 | ((sc >> 12) & 0x3F)) as u8;
        buf[at + 2] = (0x80 | ((sc >> 6) & 0x3F)) as u8;
        buf[at + 3] = (0x80 | (sc & 0x3F)) as u8;
        at += 4;
    }
    at
}

fn app_int(buf: &mut [u8], mut at: usize, n: i64) -> usize {
    let mut mag: u64;
    if n < 0 {
        buf[at] = b'-';
        at += 1;
        mag = 0u64.wrapping_sub(n as u64);
    } else {
        mag = n as u64;
    }
    let mut tmp = [0u8; 24];
    let mut len = 0usize;
    if mag == 0 {
        buf[at] = b'0';
        return at + 1;
    }
    while mag > 0 {
        tmp[len] = b'0' + (mag % 10) as u8;
        len += 1;
        mag /= 10;
    }
    while len > 0 {
        len -= 1;
        buf[at] = tmp[len];
        at += 1;
    }
    at
}

fn main() {
    let m: u64 = env::args()
        .nth(1)
        .and_then(|s| s.parse().ok())
        .unwrap_or(200_000);
    let cap = (m as usize) * 72 + 64;
    let mut buf: Vec<u8> = vec![0u8; cap];
    let mut at: usize = 0;
    for _ in 0..m {
        at = app_scalar(&mut buf, at, 65);
        at = app_scalar(&mut buf, at, 233);
        at = app_scalar(&mut buf, at, 8364);
        at = app_scalar(&mut buf, at, 128512);
        at = app_scalar(&mut buf, at, 0);
        at = app_scalar(&mut buf, at, 65534);
        at = app_int(&mut buf, at, 0);
        at = app_int(&mut buf, at, 42);
        at = app_int(&mut buf, at, -42);
        at = app_int(&mut buf, at, i64::MAX);
        at = app_int(&mut buf, at, i64::MIN);
    }
    let mut h: u32 = 0;
    for i in 0..at {
        h = (h.wrapping_mul(31).wrapping_add(buf[i] as u32)) & 65535;
    }
    println!("{} {}", at, h);
}
