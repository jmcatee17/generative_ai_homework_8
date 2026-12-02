#!/usr/bin/env python3
"""The same idea at production strength: llama.cpp enforces a context-free
grammar (arith.gbnf) inside its sampler.

Usage
  python gbnf_demo.py --gguf /path/to/model.gguf
  python gbnf_demo.py --check-grammar        # only load the grammar, no model

Equivalent with the llama.cpp CLI, no Python needed:
  llama-cli -m model.gguf --grammar-file arith.gbnf -n 48 \
      -p "Write an arithmetic expression equal to 24 using 1, 3, 4 and 6: "
"""
import argparse
from pathlib import Path

from llama_cpp import Llama, LlamaGrammar

from arith_check import parses

HERE = Path(__file__).resolve().parent
PROMPT = "Write an arithmetic expression equal to 24 using 1, 3, 4 and 6: "


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--gguf", help="path to any GGUF chat or completion model")
    p.add_argument("--runs", type=int, default=5)
    p.add_argument("--check-grammar", action="store_true")
    args = p.parse_args()

    grammar = LlamaGrammar.from_file(str(HERE / "arith.gbnf"))
    print("grammar loaded: arith.gbnf")
    if args.check_grammar:
        return
    if not args.gguf:
        p.error("--gguf is required unless --check-grammar is given")

    llm = Llama(model_path=args.gguf, n_ctx=512, verbose=False)
    for label, g in (("Unconstrained", None), ("Constrained by arith.gbnf", grammar)):
        print(f"\n--- {label} ---")
        good = 0
        for seed in range(args.runs):
            out = llm(PROMPT, max_tokens=48, temperature=1.0, seed=seed,
                      grammar=g, stop=["\n"])["choices"][0]["text"]
            ok = parses(out)
            good += ok
            print(f"  {'OK ' if ok else 'BAD'} {out.strip()!r}")
        print(f"  {good}/{args.runs} parse as arithmetic")
    print("\nNote: a constrained run cut off by max_tokens can stop mid-expression."
          "\nThe grammar guarantees every prefix is extendable, not that it finished.")


if __name__ == "__main__":
    main()
