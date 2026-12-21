// Byte and word count over a buffer -- Rust peer.
//
// Same buffer construction and same single pass as the Talma fixture and the
// C peer: byte i is ((i * 37) + 11) & 255; bytes are the length, words are
// maximal runs of non-separator bytes, separators being 0x20 and 0x0A.
//
// Output "<bytes> <words>\n". Length is argv[1] so one binary covers the
// scaling runs.
//
// Built at -O (matching the existing matrix practice, see
// talma_tier23/BENCHMARK_MATRIX.md).

use std::env;

fn main() {
    let n: usize = env::args()
        .nth(1)
        .and_then(|s| s.parse().ok())
        .unwrap_or(1_000_000);

    let mut buf: Vec<u8> = Vec::with_capacity(n);
    for i in 0..n {
        buf.push((((i as u64) * 37 + 11) & 255) as u8);
    }

    let mut words: usize = 0;
    let mut inw = false;
    for &b in &buf {
        if b != 32 && b != 10 {
            if !inw {
                words += 1;
            }
            inw = true;
        } else {
            inw = false;
        }
    }

    println!("{} {}", n, words);
}
