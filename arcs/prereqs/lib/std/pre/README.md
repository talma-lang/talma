# Reserved prerequisite namespace

`talma_r1` reserves the prerequisite module root `talma_prereqs/lib/` with
module namespace `std/pre/`.

The root is outside the three pinned old roots (`talma_stdlib/lib/std/`,
`talma_collections/lib/std/`, and `talma_platform/`). It holds no `.talma`
module in this tier and no public type. Future prerequisite prototype modules
use explicit `-I talma_prereqs/lib` roots, avoid module-name collisions with
existing `std/*` modules, and require a registry row in
`talma_prereqs/STRUCTURE-REGISTRY.md` before implementation.
