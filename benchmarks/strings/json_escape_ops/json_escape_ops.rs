// json_escape_ops -- Rust peer (talma_s3 JSON \u parse/join + UTF-8 encode).
use std::env;

const PAT: &[u8] = b"\\u0041\\u00e9\\ud83d\\ude00\\u20ac";

fn hexval(b: u8) -> i64 {
    if b.is_ascii_digit() { (b - b'0') as i64 }
    else if b >= b'A' && b <= b'F' { (b - b'A') as i64 + 10 }
    else if b >= b'a' && b <= b'f' { (b - b'a') as i64 + 10 }
    else { -1 }
}

fn u4(p: &[u8], n: i64, at: i64) -> i64 {
    if n < 0 || at < 0 || at > n || (n - at) < 4 { return -1; }
    let a = at as usize;
    let h0 = hexval(p[a]); let h1 = hexval(p[a+1]);
    let h2 = hexval(p[a+2]); let h3 = hexval(p[a+3]);
    if h0 < 0 || h1 < 0 || h2 < 0 || h3 < 0 { return -1; }
    (h0 << 12) | (h1 << 8) | (h2 << 4) | h3
}

fn esc(p: &[u8], n: i64, at: i64) -> i64 {
    if n < 0 || at < 0 || at > n || (n - at) < 6 { return -1; }
    let a = at as usize;
    if p[a] != b'\\' || p[a+1] != b'u' { return -1; }
    let hi = u4(p, n, at + 2);
    if hi < 0 { return -1; }
    if hi >= 0xD800 && hi <= 0xDBFF {
        if (n - at) < 12 { return -1; }
        if p[a+6] != b'\\' || p[a+7] != b'u' { return -1; }
        let lo = u4(p, n, at + 8);
        if !(0xDC00..=0xDFFF).contains(&lo) { return -1; }
        let sc = 0x10000 + ((hi - 0xD800) << 10) + (lo - 0xDC00);
        return (sc << 8) | 12;
    }
    if hi >= 0xDC00 && hi <= 0xDFFF { return -1; }
    (hi << 8) | 6
}

fn enc(sc: u32, out: &mut [u8; 4]) -> usize {
    if sc < 0x80 { out[0] = sc as u8; 1 }
    else if sc < 0x800 {
        out[0] = (0xC0 | (sc >> 6)) as u8;
        out[1] = (0x80 | (sc & 63)) as u8;
        2
    } else if sc < 0x10000 {
        out[0] = (0xE0 | (sc >> 12)) as u8;
        out[1] = (0x80 | ((sc >> 6) & 63)) as u8;
        out[2] = (0x80 | (sc & 63)) as u8;
        3
    } else {
        out[0] = (0xF0 | (sc >> 18)) as u8;
        out[1] = (0x80 | ((sc >> 12) & 63)) as u8;
        out[2] = (0x80 | ((sc >> 6) & 63)) as u8;
        out[3] = (0x80 | (sc & 63)) as u8;
        4
    }
}

fn main() {
    let n: i64 = env::args().nth(1).and_then(|s| s.parse().ok()).unwrap_or(200000);
    let m = n * 6;
    let mut base: Vec<u8> = Vec::with_capacity(m as usize);
    for i in 0..m { base.push(PAT[(i % 30) as usize]); }
    let mut cnt: u64 = 0;
    let mut h: u64 = 0;
    let mut at: i64 = 0;
    let mut out = [0u8; 4];
    while at < m {
        let packed = esc(&base, m, at);
        if packed < 0 { std::process::exit(1); }
        let sc = (packed >> 8) as u32;
        let cons = packed & 255;
        let k = enc(sc, &mut out);
        for j in 0..k { h = (h * 31 + out[j] as u64) & 65535; }
        cnt += 1;
        at += cons;
    }
    println!("{} {}", cnt, h);
}
