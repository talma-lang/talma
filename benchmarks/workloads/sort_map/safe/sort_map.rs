#![forbid(unsafe_code)]
// sort_map -- safe Rust peer.
//
// Size argv[1] is n. Element i is ((i*1103515245+12345)>>8)&65535. Sort
// ascending with in-place heapsort, map y=(x*3+7)&65535, fold sum and
// h=(h*31+y)&65535. Heapsort swaps and comparisons use bounds-checked
// slice indexing.
// Output: "<n> <sum> <hash>\n".

use std::env;

fn sift(a: &mut [u64], end: usize, mut root: usize) {
    loop {
        let child = 2 * root + 1;
        if child >= end {
            return;
        }
        let c2 = child + 1;
        let mut best = child;
        if c2 < end && a[child] < a[c2] {
            best = c2;
        }
        if a[best] > a[root] {
            a.swap(root, best);
            root = best;
        } else {
            return;
        }
    }
}

fn main() {
    let n: u64 = env::args()
        .nth(1)
        .and_then(|s| s.parse().ok())
        .unwrap_or(0);
    if n == 0 {
        std::process::exit(2);
    }
    let n = n as usize;
    let mut a: Vec<u64> = vec![0; n];
    for (i, slot) in a.iter_mut().enumerate() {
        *slot = ((((i as u64) * 1103515245 + 12345) >> 8) & 65535) as u64;
    }
    let mut i = (n / 2) as isize - 1;
    while i >= 0 {
        sift(&mut a, n, i as usize);
        i -= 1;
    }
    let mut end = n - 1;
    while end > 0 {
        a.swap(0, end);
        sift(&mut a, end, 0);
        end -= 1;
    }
    let mut sum: u64 = 0;
    let mut h: u64 = 0;
    for &x in &a {
        let y = (x * 3 + 7) & 65535;
        sum += y;
        h = (h * 31 + y) & 65535;
    }
    println!("{} {} {}", n, sum, h);
}
