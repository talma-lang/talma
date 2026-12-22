// json_filter -- Rust peer.
//
// Generates a deterministic JSON array of m objects:
//   {"id":i,"score":s,"tag":"t\"<d>\u0030","nest":{"x":x,"y":y}}
// with s=(i*37+11)%1000, d=i%10, x=(i*13+5)%17, y=(i*7+9)%13.
// Parses it with a fixture-local parser (handles \" and \uXXXX ASCII escapes
// and the fixed nested object schema), selects score % 11 == 3, and folds
// id+score+x+y+decoded-tag-length into acc = (acc*31+sum)&65535.
//
// Output: "<count> <acc>\n". Size is argv[1] record count.

use std::env;

fn app_num(buf: &mut Vec<u8>, mut n: u64) {
    if n == 0 {
        buf.push(b'0');
        return;
    }
    let mut tmp = [0u8; 32];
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

fn app_str(buf: &mut Vec<u8>, s: &[u8]) {
    buf.extend_from_slice(s);
}

fn expect_lit(p: &[u8], i: &mut usize, lit: &[u8]) -> bool {
    if p.len() < *i + lit.len() {
        return false;
    }
    if &p[*i..*i + lit.len()] != lit {
        return false;
    }
    *i += lit.len();
    true
}

fn parse_num(p: &[u8], i: &mut usize) -> Option<u64> {
    let mut v: u64 = 0;
    let mut digits = 0;
    while *i < p.len() && p[*i].is_ascii_digit() {
        v = v * 10 + u64::from(p[*i] - b'0');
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
    if p.len() < i + 4 {
        return false;
    }
    p[i..i + 4].iter().all(|b| b.is_ascii_hexdigit())
}

fn parse_str(p: &[u8], i: &mut usize) -> Option<u64> {
    let mut n: u64 = 0;
    loop {
        if *i >= p.len() {
            return None;
        }
        let b = p[*i];
        if b == b'"' {
            *i += 1;
            return Some(n);
        }
        if b == b'\\' {
            if *i + 1 >= p.len() {
                return None;
            }
            let e = p[*i + 1];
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
    buf.push(b'[');
    for i in 0..m {
        if i > 0 {
            buf.push(b',');
        }
        app_str(&mut buf, b"{\"id\":");
        app_num(&mut buf, i);
        app_str(&mut buf, b",\"score\":");
        app_num(&mut buf, (i * 37 + 11) % 1000);
        app_str(&mut buf, b",\"tag\":\"t\\\"");
        app_num(&mut buf, i % 10);
        app_str(&mut buf, b"\\u0030\"");
        app_str(&mut buf, b",\"nest\":{\"x\":");
        app_num(&mut buf, (i * 13 + 5) % 17);
        app_str(&mut buf, b",\"y\":");
        app_num(&mut buf, (i * 7 + 9) % 13);
        app_str(&mut buf, b"}}");
    }
    buf.push(b']');

    let mut pos: usize = 0;
    if !expect_lit(&buf, &mut pos, b"[") {
        std::process::exit(1);
    }
    let mut count: u64 = 0;
    let mut acc: u64 = 0;
    for i in 0..m {
        if i > 0 {
            if pos >= buf.len() || buf[pos] != b',' {
                std::process::exit(1);
            }
            pos += 1;
        }
        if !parse_record(&buf, &mut pos, &mut count, &mut acc) {
            std::process::exit(1);
        }
    }
    if pos + 1 != buf.len() || buf[pos] != b']' {
        std::process::exit(1);
    }
    println!("{} {}", count, acc);
}
