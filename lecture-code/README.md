# Generation You Can Verify: lecture code

Demo code for the MPCS 57200 lecture. Each folder matches one part of the deck.
Every sample file also starts with a `Run:` line and the output to expect.

| Folder | Lecture part | What it holds |
| --- | --- | --- |
| `part1_lean/` | 1. Generate, then verify | Lean: hello world, `rfl`, the definition of `Nat`, accepted and rejected proofs |
| `part2_constrained/` | 2. Constrained decoding | Logit masking by hand; GBNF grammars for llama.cpp |
| `part3_verifiers/` | 3. Checkers as verifiers | Dafny and Z3 hello worlds, SMT step by step, the LLM + Dafny repair loop |
| `part4_limits/` | 4. Limits | A weak spec and a cheat that both "verify" |

Within each folder the tables below list files in the order the slides use them.

## One-time setup

Commands are for Ubuntu or WSL2. Run them from the `lecture-code` folder.

### Python (parts 2 and 3)

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
python -m pip install transformers tokenizers z3-solver openai
```

Use `python -m pip`, not `pip`, if the folder path contains a space. In later
sessions, run `source .venv/bin/activate` again first.

The grammar demos also need llama.cpp's Python bindings, which compile from
source (several minutes):

```bash
sudo apt-get install -y build-essential cmake
python -m pip install llama-cpp-python
```

### Dafny (parts 3 and 4)

```bash
sudo apt-get install -y dotnet-sdk-8.0 unzip
cd ~
curl -LO https://github.com/dafny-lang/dafny/releases/download/v4.11.0/dafny-4.11.0-x64-ubuntu-22.04.zip
unzip dafny-4.11.0-x64-ubuntu-22.04.zip           # creates ~/dafny/
echo 'export PATH="$HOME/dafny:$PATH"' >> ~/.bashrc && source ~/.bashrc
dafny --version                                    # 4.11.0
```

### Lean (part 1)

Nothing to install. Open https://live.lean-lang.org, delete what is in the
editor, and paste the file in. Errors appear underlined in the editor and in
the panel on the right; no errors means every proof was accepted.

### A GGUF model (grammar demos only)

Any GGUF model that llama.cpp can load will do, for example the one used in
the SemIf lab. Below, `MODEL` stands for its path.

### An API key (live repair loop only)

```bash
export OPENROUTER_API_KEY=...
```

## Running every sample

Run each command from inside the folder named in the heading.

### part1_lean (Part 1)

| File | How to run | Expected |
| --- | --- | --- |
| `Hello.lean` | paste into live.lean-lang.org | `#eval` shows `"Hello, world!"`, no errors |
| `Rfl.lean` | paste into live.lean-lang.org | no errors; uncomment the last two examples to see `rfl` fail |
| `NatDef.lean` | paste into live.lean-lang.org | no errors; uncomment the marked example to see `rfl` fail |
| `Accept.lean` | paste into live.lean-lang.org | no errors, no output |
| `Reject.lean` | paste into live.lean-lang.org | three errors, one per example |

### part2_constrained (Part 2)

| File | How to run | Expected |
| --- | --- | --- |
| `mask_demo.py` | `python mask_demo.py --selftest` | 0/5 unconstrained match, 5/5 constrained match |
| `mask_demo.py` | `python mask_demo.py` | same shape of output with SmolLM2-360M (downloads on first run) |
| `hello.gbnf` | `python run_grammar.py --grammar hello.gbnf --gguf MODEL --prompt "Is 7 prime? Answer: "` | every output is `yes` or `no` |
| `greeting.gbnf` | `python run_grammar.py --grammar greeting.gbnf --gguf MODEL --prompt "Greet someone: "` | outputs like `Hello, Ada!` |
| `arith.gbnf` | `python gbnf_demo.py --gguf MODEL` | constrained outputs all parse as arithmetic |
| `arith_check.py` | `python arith_check.py` | `all 12 cases pass` |

Options for `mask_demo.py`: `--model <hub id>`, `--prompt "..."`, `--runs 5`.

To check that a grammar parses without a model:
`python run_grammar.py --grammar hello.gbnf --check` or `python gbnf_demo.py --check-grammar`.

With the llama.cpp command line instead of Python:
`llama-cli -m MODEL --grammar-file hello.gbnf -n 8 -p "Is 7 prime? Answer: "`.

### part3_verifiers (Part 3)

| File | How to run | Expected |
| --- | --- | --- |
| `Hello.dfy` | `dafny run Hello.dfy` | `Hello, world!` |
| `Abs.dfy` | `dafny verify Abs.dfy` | `1 verified, 0 errors` |
| `AbsBroken.dfy` | `dafny verify AbsBroken.dfy` | `a postcondition could not be proved` |
| `hello_z3.py` | `python hello_z3.py` | `[y = 3, x = 7]`, `no solution`, `proved`, `counterexample [x = 0]` |
| `smt_steps.py` | `python smt_steps.py` | `sat`, `unsat`, `sat`, `unsat`, `sat` with example values |
| `SumTo.dfy` | `dafny verify SumTo.dfy` | `2 verified, 0 errors` |
| `repair_loop.py` | `python repair_loop.py --mock` | fails rounds 1 and 2, `VERIFIED in 3 round(s).` |
| `repair_loop.py` | `python repair_loop.py --model openrouter/auto` | verifies within 5 rounds, or reports that it did not |

If `dafny run Hello.dfy` fails with a .NET or NuGet error, use
`dafny run Hello.dfy --target py`, which runs through Python instead.

In the repair loop the model writes only the method body. The script pastes it
under `BinarySearch.spec.dfy`, so the spec cannot be weakened, and rejects any
body containing `assume`, `expect` or a `{:attribute}` before calling the verifier.

Two things to try:

1. Delete the `requires` line from `BinarySearch.spec.dfy` and rerun with
   `--mock`. The correct body no longer verifies.
2. Point it at your own spec: `python repair_loop.py --spec Mine.spec.dfy --model <id>`.

Other options: `--rounds 5`, `--dafny /path/to/dafny`, and the `LLM_BASE_URL`
environment variable for another OpenAI-compatible endpoint.

### part4_limits (Part 4)

| File | How to run | Expected |
| --- | --- | --- |
| `WeakSort.dfy` | `dafny verify WeakSort.dfy` | `2 verified, 1 error`: `WeakSort` passes, `StrongSort` is rejected |
| `Cheat.dfy` | `dafny verify Cheat.dfy` | `1 verified, 0 errors` plus a warning; see the file header |

## What was tested

Run on Ubuntu 24.04 with Dafny 4.11.0, Lean 4.24.0 (command line) and Python 3.13.
Every row above produced the expected output, except these, which were not run:

- `dafny run Hello.dfy` without `--target py` (needs a NuGet download)
- `mask_demo.py` with a real Hugging Face model
- `run_grammar.py` and `gbnf_demo.py` generating with a GGUF model (the grammars were loaded and parsed, not sampled from)
- `repair_loop.py` in live mode against an LLM
- pasting into live.lean-lang.org (the Lean files were checked with the `lean` command instead)
- the setup commands themselves on a fresh machine
