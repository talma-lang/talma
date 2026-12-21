# Chapter 1. What is a compiler?

A compiler is a program that translates source code from one language into another, preserving its meaning. In practice the source is something a person writes, like Python, C, or Talma, and the target is something a machine can run directly, like x86_64 assembly or WebAssembly. The translation has to be *meaning-preserving*: whatever the source said the program should do, the target has to do it too.

That definition is broad on purpose. A C compiler going to assembly is a compiler. A TypeScript compiler going to JavaScript is also a compiler, though some people call it a "transpiler." The word transpiler is mostly fashion; there is no technical line between the two. If a tool reads source A and writes source B with the same behavior, it is a compiler.

The term comes from the 1950s. Grace Hopper used "compiler" for a tool that *compiled* a program out of pre-written subroutines, closer to what we would now call a linker. The modern usage, where "compiler" means the translator itself, settled in over the following decade. The history matters only because the older meaning is sometimes still visible in jargon (the term "compilation unit," for example, is a leftover from when compiling meant assembling pieces).

## The conventional layers

Most compilers are organized as a pipeline. Source goes in one end, target comes out the other, and in between are stages with names that have been standard since the 1970s. You will see these names in textbooks, in compiler source code, and in compiler error messages.

**Frontend.** Reads the source and turns it into a structured representation. The frontend is the part of the compiler that knows what the source *language* looks like. If you change the language, the frontend changes. Inside the frontend you typically find:

- A **lexer** (also called a **tokenizer** or **scanner**), which turns the raw text into a stream of *tokens*: keywords, identifiers, numbers, punctuation. The lexer's job is to skip whitespace and comments and hand the next stage a stream of meaningful chunks.
- A **parser**, which takes the token stream and builds a tree. The tree, called an *AST* (abstract syntax tree), represents the program's structure: this expression is inside this function, this argument belongs to this call.
- An **elaborator**, which walks the AST and works out things the parser could not. Which name refers to which definition. Whether the types line up. Whether tail-position calls really are in tail position. The elaborator is where a tree of *syntax* becomes a tree of *meaning*. A note on the name: "elaborator" is the term used in this journey and it comes from the Lisp and proof-assistant traditions. Other compiler shops use other words for roughly the same stage. LLVM and rustc call it **semantic analysis** (often split across **name resolution**, **type checking**, and **borrow checking**). Older textbooks call it **semantic analysis** or **the static checker**. A reader who opens those projects' source will not find a file or module called "elaborator." The work is the same; the label varies.

**Intermediate representation (IR).** A representation of the program that sits between the source language and the target. The IR is deliberately not the source language and not the target; it is something in the middle, designed to be easy to optimize and easy to lower. A compiler may have several IRs at different levels of abstraction. The phrase "lowering" refers to translating from a higher-level IR into a lower-level one (or all the way to target code).

Why have an IR at all? Two reasons that compound. First, a single IR lets one backend serve several frontends: if Cranelift accepts CLIF, then any compiler that emits CLIF can use Cranelift as its backend, regardless of the source language. The same logic runs the other way: a single frontend can target several backends if it stops at an IR they all accept. Second, optimizers want to operate on something more uniform than source code. Source languages have many ways to say the same thing; an IR collapses those into a smaller, more regular set of constructs that an optimizer can analyze without re-parsing the surface every time. Talma's IR is CLIF text, the format Cranelift accepts. Chapter 3 covers it specifically.

**Backend.** Reads the IR and emits target code. The backend is the part of the compiler that knows what the *target* looks like. If you change the target (from x86_64 to ARM64, say), the backend changes, but in principle the frontend does not. Inside the backend you typically find:

- An **optimizer**, which rewrites the IR to make the program faster or smaller without changing what it does. Many optimizations are well-known and reusable across languages: dead code elimination, common subexpression elimination, inlining.
- A **code generator** (or **codegen**), which emits the actual target instructions. On a real CPU this means picking registers, scheduling instructions, deciding how function calls happen.
- An **assembler**, which turns textual instructions into the binary encoding the machine executes. This layer is sometimes packaged as a separate tool (called `as` on Unix-like systems, invoked by the C compiler as part of its toolchain), but conceptually it is the bottom of the backend. The word "assembler" gets used in two senses, both correct: the *layer* inside a compiler that does this translation, and the *separate tool* that performs it. Chapter 3 introduces Talma's specific assembler, which is the latter (a small Rust program that wraps Cranelift).

These names ("frontend," "backend," "IR," "lexer," "parser," "AST") are field conventions, not invented by any one project. You will see them in the LLVM documentation, in GCC's source tree, in academic papers, and in this journey. They are the vocabulary you need to read other compiler documentation later.

## Why this structure?

The pipeline shape is not aesthetic. Each layer is something you can reason about, test, and replace on its own. The frontend can be swapped for another language frontend without rewriting the backend. The backend can be swapped for another target without rewriting the frontend. The IR is the contract between them.

Real compilers do not always have every layer cleanly separated. Some are small enough to skip the optimizer. Some merge lex and parse. Some have multiple IRs in series. But the *vocabulary* travels: when someone says "my frontend is finished but I'm still working on the backend," that sentence means the same thing in any compiler project.

## What a compiler is not

- Not an **interpreter**. An interpreter reads source code (or a representation of it) and *executes* it directly, without producing a separate output. Python's `python` is an interpreter; the Go toolchain's `go run` invokes a compiler followed by an immediate run. The two approaches mix: many language implementations compile to a compact instruction format called *bytecode*, then interpret the bytecode (Python, Java, C#, Erlang).
- Not an **assembler**, in the narrow sense. An assembler converts assembly-language text into machine code. It does one layer of what a compiler does. In a typical Unix toolchain the C compiler invokes the assembler as a separate program, but conceptually the assembler is the bottom of the backend.
- Not a **linker**. A linker takes several already-compiled object files and combines them into a single executable. Linking is a separate concern; many compilers do not include a linker and rely on the system's linker (`ld` on Unix-like systems) to finish the job.

These distinctions matter because the terms get used loosely in conversation and the precision is sometimes load-bearing. When this journey says "compiler," it means the translator itself. When it says "linker" or "assembler," it means those specific tools.

---

What has been introduced here is just vocabulary. Subsequent chapters will use these words without re-explaining them. The next chapter takes a different angle: not the *structure* of a compiler, but the *runtime* the compiled output expects to run on, and what it means for a language to have one or not have one.
