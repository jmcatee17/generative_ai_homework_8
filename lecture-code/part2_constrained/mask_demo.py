#!/usr/bin/env python3
"""Constrained decoding by hand: mask the logits so only tokens that keep the
output inside a pattern can be sampled.

The pattern here is an ISO date, YYYY-MM-DD, written as the template
"dddd-dd-dd" (d = any digit, anything else = that literal character).

Usage
  python mask_demo.py --selftest          # tiny random model, no download
  python mask_demo.py                     # real model from the Hugging Face hub
  python mask_demo.py --model <hub id> --prompt "..." --runs 5

What to show the class
  1. Unconstrained runs: the format drifts.
  2. Top-10 next tokens before and after the mask at the first step.
  3. Constrained runs: every output matches, every time.
"""
import argparse
import re

import torch
from transformers import LogitsProcessor, LogitsProcessorList

TEMPLATE = "dddd-dd-dd"
PATTERN = re.compile(r"\d{4}-\d{2}-\d{2}")


def fits(template: str, pos: int, text: str) -> bool:
    """Can `text` be written into the template starting at position `pos`?"""
    if not text or pos + len(text) > len(template):
        return False
    for want, got in zip(template[pos:], text):
        if want == "d":
            # Deliberately not got.isdigit(): that also accepts characters
            # such as superscript two, which are not ASCII digits.
            if got not in "0123456789":
                return False
        elif want != got:
            return False
    return True


class TemplateMask(LogitsProcessor):
    """Set the logit of every token that would break the template to -inf."""

    def __init__(self, tokenizer, template: str, prompt_len: int):
        self.tok = tokenizer
        self.template = template
        self.prompt_len = prompt_len
        # The text each token id produces, computed once.
        self.pieces = [tokenizer.decode([i]) for i in range(len(tokenizer))]
        self.special = set(tokenizer.all_special_ids)
        self.cache = {}  # position in template -> tensor of allowed token ids

    def allowed_ids(self, pos: int) -> torch.Tensor:
        if pos not in self.cache:
            if pos >= len(self.template):          # template complete: stop
                ids = [self.tok.eos_token_id]
            else:
                ids = [i for i, piece in enumerate(self.pieces)
                       if i not in self.special
                       and fits(self.template, pos, piece)]
            self.cache[pos] = torch.tensor(ids, dtype=torch.long)
        return self.cache[pos]

    def __call__(self, input_ids, scores):
        masked = torch.full_like(scores, float("-inf"))
        for row in range(input_ids.shape[0]):
            so_far = self.tok.decode(input_ids[row, self.prompt_len:])
            ids = self.allowed_ids(len(so_far)).to(scores.device)
            masked[row, ids] = scores[row, ids]
        return masked


def top_k(tokenizer, logits, k=10):
    probs = torch.softmax(logits, dim=-1)
    values, ids = probs.topk(k)
    return [(repr(tokenizer.decode([i])), float(v)) for v, i in zip(values, ids)]


def tiny_random_model():
    """A 2-layer GPT-2 with random weights and a small BPE tokenizer trained
    in memory. It knows nothing, which makes the point: the mask guarantees
    the FORM of the output even when the model has no idea about the CONTENT."""
    from tokenizers import Tokenizer, decoders, models, pre_tokenizers, trainers
    from transformers import GPT2Config, GPT2LMHeadModel, PreTrainedTokenizerFast

    corpus = ["The meeting is on 2026-12-01 at noon.",
              "Invoice 0012 was paid 2025-03-17, total 128.50 dollars.",
              "Call me at 312-555-0100 before the 4th of July, 1999-07-04."] * 50
    raw = Tokenizer(models.BPE(unk_token="<unk>"))
    raw.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False)
    raw.decoder = decoders.ByteLevel()
    raw.train_from_iterator(corpus, trainers.BpeTrainer(
        vocab_size=300, special_tokens=["<unk>", "<eos>"],
        initial_alphabet=pre_tokenizers.ByteLevel.alphabet()))
    tok = PreTrainedTokenizerFast(tokenizer_object=raw, unk_token="<unk>",
                                  eos_token="<eos>", pad_token="<eos>")
    torch.manual_seed(0)
    model = GPT2LMHeadModel(GPT2Config(
        vocab_size=len(tok), n_layer=2, n_head=2, n_embd=64, n_positions=128,
        eos_token_id=tok.eos_token_id, bos_token_id=tok.eos_token_id))
    return tok, model


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--model", default="HuggingFaceTB/SmolLM2-360M-Instruct")
    p.add_argument("--prompt", default="When did Apollo 11 land on the Moon? "
                                       "Answer with the date only.")
    p.add_argument("--runs", type=int, default=5)
    p.add_argument("--selftest", action="store_true",
                   help="use a tiny random model; needs no download")
    args = p.parse_args()

    if args.selftest:
        tok, model = tiny_random_model()
    else:
        from transformers import AutoModelForCausalLM, AutoTokenizer
        tok = AutoTokenizer.from_pretrained(args.model)
        model = AutoModelForCausalLM.from_pretrained(args.model)
    model.eval()

    if getattr(tok, "chat_template", None):
        text = tok.apply_chat_template(
            [{"role": "user", "content": args.prompt}],
            tokenize=False, add_generation_prompt=True)
        inputs = tok(text, return_tensors="pt", add_special_tokens=False)
    else:
        inputs = tok(args.prompt + "\nDate: ", return_tensors="pt")
    prompt_len = inputs["input_ids"].shape[1]
    mask = TemplateMask(tok, TEMPLATE, prompt_len)
    gen = dict(do_sample=True, temperature=1.0, max_new_tokens=16,
               pad_token_id=tok.eos_token_id)

    def run(label, processors):
        good = 0
        print(f"\n--- {label} ---")
        for _ in range(args.runs):
            out = model.generate(**inputs, **gen, logits_processor=processors)
            answer = tok.decode(out[0, prompt_len:], skip_special_tokens=True)
            ok = bool(PATTERN.fullmatch(answer))
            good += ok
            print(f"  {'OK ' if ok else 'BAD'} {answer!r}")
        print(f"  {good}/{args.runs} match {PATTERN.pattern}")
        return good

    run("1. Unconstrained", LogitsProcessorList())

    print("\n--- 2. First step: top 10 tokens before and after the mask ---")
    with torch.no_grad():
        logits = model(**inputs).logits[:, -1, :]
    before = top_k(tok, logits[0])
    after = top_k(tok, mask(inputs["input_ids"], logits)[0])
    print(f"  {'before':<28}{'after'}")
    for (b_tok, b_p), (a_tok, a_p) in zip(before, after):
        print(f"  {b_tok:<16}{b_p:>8.4f}    {a_tok:<16}{a_p:>8.4f}")
    n_allowed = len(mask.allowed_ids(0))
    print(f"  tokens allowed at step 0: {n_allowed} of {len(tok)}")

    good = run("3. Constrained", LogitsProcessorList([mask]))
    assert good == args.runs, "the mask let an invalid output through"
    print("\nEvery constrained output matches. That is a guarantee about form."
          "\nWhether the date is the RIGHT date is a separate question.")


if __name__ == "__main__":
    main()
