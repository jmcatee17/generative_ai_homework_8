#!/usr/bin/env python3
"""Run any GBNF grammar against a local GGUF model with llama-cpp-python.

Run:
  python run_grammar.py --grammar hello.gbnf --check
  python run_grammar.py --grammar hello.gbnf --gguf /path/to/model.gguf \\
      --prompt "Is Paris the capital of France? Answer: "
  python run_grammar.py --grammar greeting.gbnf --gguf /path/to/model.gguf \\
      --prompt "Greet the first programmer: "
"""
import argparse

from llama_cpp import Llama, LlamaGrammar


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--grammar", required=True, help="path to a .gbnf file")
    p.add_argument("--gguf", help="path to a GGUF model")
    p.add_argument("--prompt", default="Answer: ")
    p.add_argument("--runs", type=int, default=3)
    p.add_argument("--check", action="store_true", help="only load the grammar")
    args = p.parse_args()

    grammar = LlamaGrammar.from_file(args.grammar)
    print(f"grammar loaded: {args.grammar}")
    if args.check:
        return
    if not args.gguf:
        p.error("--gguf is required unless --check is given")

    llm = Llama(model_path=args.gguf, n_ctx=512, verbose=False)
    for seed in range(args.runs):
        out = llm(args.prompt, max_tokens=32, temperature=1.0, seed=seed,
                  grammar=grammar)["choices"][0]["text"]
        print(f"  {out!r}")


if __name__ == "__main__":
    main()
