// json_filter -- Rust peer.
//
// Generates a deterministic JSON array of m objects:
//   {"id":i,"score":s,"tag":"t\"<d>\u0030","nest":{"x":x,"y":y}}
// with s=(i*37+11)%1000, d=i%10, x=(i*13+5)%17, y=(i*7+9)%13.
// Parses it with a fixture-local parser (handles \" and \uXXXX ASCII escapes
// and the fixed nested object schema), selects score % 11 == 3, and folds
// id+score+x+y+decoded-tag-length into acc = (acc*31+sum)&65535.
//
// The generator writes into a reserved buffer and the parser compares
// literals byte by byte with the first-mismatch early out, matching the C
// and Talma peers.
//
// Output: "<count> <acc>\n". Size is argv[1] record count.

use std::env;

unsafe fn app_num(buf: *mut u8, mut at: usize, mut n: u64) -> usize {
    if n == 0 {
        *buf.add(at) = b'0';
        return at + 1;
    }
    let mut tmp = [0u8; 32];
    let mut len = 0;
    while n > 0 {
        // A u64 has at most 20 decimal digits, so len < 32 holds here.
        *tmp.get_unchecked_mut(len) = b'0' + (n % 10) as u8;
        len += 1;
        n /= 10;
    }
    while len > 0 {
        len -= 1;
        *buf.add(at) = *tmp.get_unchecked(len);
        at += 1;
    }
    at
}

unsafe fn app_str(buf: *mut u8, mut at: usize, s: &[u8]) -> usize {
    let mut k = 0;
    while k < s.len() {
        *buf.add(at) = *s.get_unchecked(k);
        at += 1;
        k += 1;
    }
    at
}

fn expect_lit(p: &[u8], i: &mut usize, lit: &[u8]) -> bool {
    let base = *i;
    let pp = p.as_ptr();
    let lp = lit.as_ptr();
    let mut k = 0;
    while k < lit.len() {
        // The generated array is validated by this parser, and the C and
        // Talma peers read the same byte sequence without a separate length
        // check; the loop stops on the first mismatching byte.
        let lb = unsafe { *lp.add(k) };
        let pb = unsafe { *pp.add(base + k) };
        if pb != lb {
            return false;
        }
        k += 1;
    }
    *i = base + k;
    true
}

fn parse_num(p: &[u8], i: &mut usize) -> Option<u64> {
    let mut v: u64 = 0;
    let mut digits = 0;
    let pp = p.as_ptr();
    loop {
        // The generated array always has a non-digit separator after each
        // number, matching the C and Talma parser loop condition.
        let b = unsafe { *pp.add(*i) };
        if b < b'0' || b > b'9' {
            break;
        }
        v = v * 10 + u64::from(b - b'0');
        *i += 1;
        digits += 1;
    }
    if digits == 0 {
        None
    } else {
        Some(v)
    }
}

fn hex4(p: &[u8], i: usize) -> bool {
    let pp = p.as_ptr();
    for k in 0..4 {
        let b = unsafe { *pp.add(i + k) };
        let ok = (b >= b'0' && b <= b'9')
            || (b >= b'a' && b <= b'f')
            || (b >= b'A' && b <= b'F');
        if !ok {
            return false;
        }
    }
    true
}

fn parse_str(p: &[u8], i: &mut usize) -> Option<u64> {
    let mut n: u64 = 0;
    let pp = p.as_ptr();
    loop {
        let b = unsafe { *pp.add(*i) };
        if b == b'"' {
            *i += 1;
            return Some(n);
        }
        if b == b'\\' {
            let e = unsafe { *pp.add(*i + 1) };
            if e == b'u' {
                if !hex4(p, *i + 2) {
                    return None;
                }
                *i += 6;
                n += 1;
            } else if e == 0 {
                return None;
            } else {
                *i += 2;
                n += 1;
            }
        } else if b == 0 {
            return None;
        } else {
            *i += 1;
            n += 1;
        }
    }
}

fn parse_record(
    p: &[u8],
    i: &mut usize,
    count: &mut u64,
    acc: &mut u64,
) -> bool {
    if !expect_lit(p, i, b"{\"id\":") {
        return false;
    }
    let id = match parse_num(p, i) {
        Some(v) => v,
        None => return false,
    };
    if !expect_lit(p, i, b",\"score\":") {
        return false;
    }
    let score = match parse_num(p, i) {
        Some(v) => v,
        None => return false,
    };
    if !expect_lit(p, i, b",\"tag\":\"") {
        return false;
    }
    let taglen = match parse_str(p, i) {
        Some(v) => v,
        None => return false,
    };
    if !expect_lit(p, i, b",\"nest\":{\"x\":") {
        return false;
    }
    let x = match parse_num(p, i) {
        Some(v) => v,
        None => return false,
    };
    if !expect_lit(p, i, b",\"y\":") {
        return false;
    }
    let y = match parse_num(p, i) {
        Some(v) => v,
        None => return false,
    };
    if !expect_lit(p, i, b"}}") {
        return false;
    }
    if score % 11 == 3 {
        *count += 1;
        *acc = (*acc * 31 + id + score + x + y + taglen) & 65535;
    }
    true
}

fn main() {
    let m: u64 = env::args()
        .nth(1)
        .and_then(|s| s.parse().ok())
        .unwrap_or(0);
    if m == 0 {
        std::process::exit(2);
    }
    let cap = (m as usize) * 128 + 64;
    let mut buf: Vec<u8> = Vec::with_capacity(cap);
    let mut at = 1usize;
    unsafe {
        let base = buf.as_mut_ptr();
        *base = b'[';
        for i in 0..m {
            if i > 0 {
                *base.add(at) = b',';
                at += 1;
            }
            at = app_str(base, at, b"{\"id\":");
            at = app_num(base, at, i);
            at = app_str(base, at, b",\"score\":");
            at = app_num(base, at, (i * 37 + 11) % 1000);
            at = app_str(base, at, b",\"tag\":\"t\\\"");
            at = app_num(base, at, i % 10);
            at = app_str(base, at, b"\\u0030\"");
            at = app_str(base, at, b",\"nest\":{\"x\":");
            at = app_num(base, at, (i * 13 + 5) % 17);
            at = app_str(base, at, b",\"y\":");
            at = app_num(base, at, (i * 7 + 9) % 13);
            at = app_str(base, at, b"}}");
        }
        *base.add(at) = b']';
        at += 1;
        buf.set_len(at);
    }

    let mut pos: usize = 0;
    if !expect_lit(&buf, &mut pos, b"[") {
        std::process::exit(1);
    }
    let mut count: u64 = 0;
    let mut acc: u64 = 0;
    for i in 0..m {
        if i > 0 {
            if unsafe { *buf.as_ptr().add(pos) } != b',' {
                std::process::exit(1);
            }
            pos += 1;
        }
        if !parse_record(&buf, &mut pos, &mut count, &mut acc) {
            std::process::exit(1);
        }
    }
    if pos + 1 != at || unsafe { *buf.as_ptr().add(pos) } != b']' {
        std::process::exit(1);
    }
    println!("{} {}", count, acc);
}
