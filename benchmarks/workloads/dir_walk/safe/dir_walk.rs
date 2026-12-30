#![forbid(unsafe_code)]
// dir_walk -- safe Rust peer.
//
// Recursively walks argv[1], counting directories including the root,
// counting regular files, and summing metadata length of regular files.
// Output is independent of the root path: "<files> <dirs> <bytes>\n".

use std::env;
use std::fs;
use std::path::Path;

struct Stats {
    dirs: u64,
    files: u64,
    bytes: u64,
}

fn walk(path: &Path, st: &mut Stats) -> Result<(), std::io::Error> {
    st.dirs += 1;
    for entry in fs::read_dir(path)? {
        let entry = entry?;
        let name = entry.file_name();
        if name == "." || name == ".." {
            continue;
        }
        let child = entry.path();
        let meta = fs::metadata(&child)?;
        if meta.is_dir() {
            walk(&child, st)?;
        } else if meta.is_file() {
            st.files += 1;
            st.bytes += meta.len();
        }
    }
    Ok(())
}

fn main() {
    let root = match env::args().nth(1) {
        Some(p) => p,
        None => std::process::exit(2),
    };
    let mut st = Stats {
        dirs: 0,
        files: 0,
        bytes: 0,
    };
    if walk(Path::new(&root), &mut st).is_err() {
        std::process::exit(1);
    }
    println!("{} {} {}", st.files, st.dirs, st.bytes);
}
