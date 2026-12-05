"""Run the repository's logic engine for two short presentation examples."""

import json
from inspect import getsource
from itertools import product
from pathlib import Path
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Logic"))

import logic
import nlparser
import submission


def liar_demo():
    names = ["mark", "john", "nicole", "susan"]
    kb = logic.createModelCheckingKB()
    for name in names:
        kb.tell(logic.Atom("Object", name))
    formulas, query = submission.liar()
    for formula in formulas:
        kb.tell(formula)
    answers = {str(name): response.status for (_, name), response in kb.ask(query).items()}
    return {
        "query": str(query),
        "suspects": [
            {
                "name": name.title(),
                "crashed": answers[name],
                "truth": kb.ask(logic.Atom("TellTruth", name)).status,
            }
            for name in names
        ],
    }


SEMANTIC = {
    "5a": (submission.createRule1, ["Every person likes some cat.", "Every cat is a mammal."],
           "Every person likes some mammal?"),
    "5b": (submission.createRule2, ["There is some cat that every person likes.", "Every cat is a mammal."],
           "There is some mammal that every person likes?"),
    "5c": (submission.createRule3, [
        "Jon is a person.", "Garfield is a cat.", "Jon likes Garfield.",
        "If a person likes a cat then the former feeds the latter.",
    ], "Jon feeds Garfield?"),
}


def semantic_demo(steps, rule="5a"):
    create_rule, examples, question = SEMANTIC[rule]
    grammar = nlparser.createBaseEnglishGrammar() + [create_rule()]
    processor = nlparser.createBaseLanguageProcessor()
    kb = logic.createResolutionKB()
    transcript = []
    for sentence in [*examples[:steps], question]:
        utterance = nlparser.Utterance(sentence, processor)
        mode, formula = nlparser.parseUtterance(utterance, grammar, verbose=0)[0].form
        response = kb.tell(formula) if mode == "tell" else kb.ask(formula)
        transcript.append({
            "sentence": sentence,
            "mode": mode,
            "formula": str(formula),
            "status": response.status,
            "response": response.responseStr(),
        })
    return {"transcript": transcript}


def grade(part):
    result = subprocess.run(
        [sys.executable, "-X", "utf8", "grader.py", part],
        capture_output=True, encoding="utf-8", timeout=12,
    )
    lines = [re.sub(r"\[took [^,]+, ", "[", line) for line in result.stdout.splitlines()]
    summary = next((line.removeprefix("========== END GRADING ").strip("[]")
                    for line in lines if line.startswith("========== END GRADING ")), None)
    return {"id": part, "summary": summary, "log": "\n".join(lines).strip()}


def run_question(question):
    group, _, variant = question.partition("-")
    if group in SEMANTIC:
        rule, _, _ = SEMANTIC[group]
        count = {"5a": 5, "5b": 3, "5c": 4}[group]
        variants = [int(variant)] if variant else range(1, count + 1)
        if not all(1 <= item <= count for item in variants):
            raise ValueError("Unknown semantic test")
        return {
            **semantic_demo(5, group), "source": getsource(rule),
            "tests": [grade(f"{group}-{item}") for item in variants],
        }
    if group in {"3a", "4a"}:
        solve = submission.liar if group == "3a" else submission.ints
        formulas, query = solve()
        number = int(variant) if variant.isdigit() else None
        result = {
            "formulas": [str(formulas[number])] if number is not None else list(map(str, formulas)),
            "query": str(query),
            "source": getsource(solve),
            "tests": [grade(question if variant else f"{group}-all")],
        }
        if group == "3a" and variant == "run":
            result.update(liar_demo())
        if group == "4a" and variant == "run":
            result["inference"] = [
                line.removeprefix(">>>>> ")
                for line in result["tests"][0]["log"].splitlines() if line.startswith(">>>>> ")
            ][-1:]
        return result
    function = getattr(submission, f"formula{group}")
    formula = function()
    result = {"formulas": [str(formula)], "source": getsource(function), "tests": [grade(group)]}
    if group.startswith("1"):
        atoms = sorted({part for part in logic.allSubexpressions(formula) if part.isa(logic.Atom)}, key=str)
        models = logic.performModelChecking([formula], findAll=True)
        result["truthTable"] = {
            "headers": list(map(str, atoms)) + ["Kết quả"],
            "rows": [
                [*values, {atom for atom, value in zip(atoms, values) if value} in models]
                for values in product([False, True], repeat=len(atoms))
            ],
        }
    return result


if __name__ == "__main__":
    case, steps = sys.argv[1:]
    if case == "question":
        result = run_question(steps)
    elif case == "liar":
        result = liar_demo()
    else:
        result = semantic_demo(int(steps))
    print(json.dumps(result))
