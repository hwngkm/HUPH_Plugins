---
name: prompt-engineering
description: Designs and optimises LLM prompts and skill files - system prompts, few-shot, chain-of-thought, structured JSON output, prompt chaining, prompt evaluation, choosing prompt language for Vietnamese tasks, and writing token-lean SKILL.md files. Use when writing/fixing a prompt or skill, or when an LLM gives unstable results.
---

# Prompt Engineering

Stable, controllable, measurable prompts - focused on scientific NLP tasks: annotation, extraction, classification, summarisation. Reply to the user in Vietnamese; keep English technical terms.

## 1. Core principles
- **Specific beats long**: list the exact label set and distinguishing criteria; never "hãy đánh giá nội dung".
- **Examples beat explanation**: few-shot outperforms a long description.
- **Constrain output**: declare a JSON schema a machine can parse.
- **Separate roles**: system = role + rules + output contract; user = task + data.
- **`temperature=0`** for reproducible classification/labelling.
- **One prompt = one task**: bundling tasks is the most common cause of diluted results.

## 2. Prompt language for Vietnamese tasks
Default: **instructions in English, data and few-shot examples in Vietnamese, output language stated explicitly.**
- Cost: Vietnamese text costs more tokens. Across six open 7-9B models, Vietnamese fertility ranged from 0.83× to 1.93× English, driven almost entirely by diacritic decomposition (The Tokenization Tax, NeurIPS 2026).
- Quality: the English-instruction advantage is modest once translationese is removed - "the advantage of adopting English instructions is not overwhelming" (Enomoto et al., NAACL 2025). For culture-grounded tasks, test native-language prompts too rather than assuming English wins.
- So: keep Vietnamese wherever the content IS the signal (label definitions quoting Vietnamese cues, examples, culture-specific criteria); English for procedural instructions. When it matters, A/B both on the same eval set (§9).

## 3. Standard frame
```python
SYSTEM = """You are <specific expert role>.

TASK: <one sentence, one task>

<LABELS / SCHEMA: each valid value with distinguishing criteria; Vietnamese cue words where useful>

RULES:
- Label by overall meaning, NOT single keywords.
- Hard cases (negation, sarcasm/irony, missing context): follow real meaning, not surface form.
- When unsure: use "uncertain"/"neutral" rather than guessing.
- Give short reasoning BEFORE the conclusion.

OUTPUT: JSON only, nothing else. Free-text fields in Vietnamese."""

USER = """Data:
<text>
{text}
</text>

Return JSON exactly (no markdown, no backticks):
{{
  "reasoning": "<2-3 sentences>",
  "<label_name>": "<valid value>",
  "confidence": 0.0-1.0,
  "key_signals": ["<decisive phrases>"],
  "uncertain_aspects": ["<doubts, if any>"]
}}"""
```
Wrap data in XML tags (`<text>`) so the model separates instructions from data - also a defence when inputs contain instruction-like sentences.

## 4. Few-shot
- 3-5 examples suffice for most classification; more mostly costs tokens.
- **At least 1 hard case** (sarcasm, negation, non-assertive question, ambiguity) - where prompts break most.
- Balance labels across examples; all-same-label examples bias the model.
- Examples AFTER the rules, formatted exactly like the desired output.
- Use real expert-labelled data, never invented pretty examples.

```python
def build_few_shot_prompt(examples: list[dict], new_text: str) -> str:
    shots = "\n\n".join(
        f"Data: {ex['text']}\nOutput: {json.dumps(ex['output'], ensure_ascii=False)}"
        for ex in examples
    )
    return (f"Examples:\n\n{shots}\n\n---\n"
            f"Now process:\nData: {new_text}\nOutput:")
```

## 5. Structured output (JSON)
- Declare every field: name, type, valid set (`"a|b|c"`), required or not.
- `reasoning` BEFORE conclusion fields.
- If the API offers structured output / tool use / JSON mode, use it instead of verbal instructions.
- Validate with a schema (pydantic or similar): valid label set and `confidence` range.

```python
import json, logging
from pydantic import BaseModel, field_validator

VALID_LABELS = {"..."}  # from the project schema, never hardcoded in this skill

class LabelOutput(BaseModel):
    reasoning: str
    label: str
    confidence: float
    key_signals: list[str] = []
    uncertain_aspects: list[str] = []

    @field_validator("confidence")
    def _conf(cls, v):
        if not 0 <= v <= 1:
            raise ValueError("confidence must be 0-1")
        return v

    @field_validator("label")
    def _label(cls, v):
        if v not in VALID_LABELS:
            raise ValueError(f"label must be one of {VALID_LABELS}")
        return v

def parse_output(raw: str) -> LabelOutput | None:
    raw = raw.strip()
    if raw.startswith("```"):                       # model ignored the rule and fenced it
        raw = "\n".join(raw.split("\n")[1:-1])
    try:
        return LabelOutput(**json.loads(raw))
    except (json.JSONDecodeError, ValueError) as e:
        logging.warning("Parse error: %s | raw=%s", e, raw[:100])
        return None                                  # counts toward parse failure rate
```
Track parse failure rate as a quality metric and keep raw outputs on failure; never silently skip.

## 6. Chain-of-thought
- For multi-step reasoning (weighing evidence, arithmetic, conditional decisions).
- List steps when order matters: *identify subject -> identify claim -> assess evidence -> JSON verdict*.
- Classification: keep reasoning **short, 1-3 sentences**. Long CoT talks the model into wrong labels and burns tokens.

## 7. Extraction
- Output an object with predefined keys (one list per entity type).
- Extract **only directly mentioned entities**; no inference.
- State normalisation rules (abbreviation -> canonical) with 1-2 mapping examples.
- No entity -> `[]`, never `null`, never drop the key.

## 8. Prompt chaining
Split when one prompt does different kinds of work: extract -> normalise -> classify. Each link has its own in/out schema and is testable alone, so failures are localisable.

## 9. Evaluating prompts
Never tune by feel. Measure each version on the **same set of ≥ 20 samples** (gold labels if available), next to a non-LLM baseline (majority class, keyword/BM25, TF-IDF + logistic regression). A model is better only when it beats that baseline on the same samples.

| Metric | Meaning |
|---|---|
| `parse_success_rate` | share of outputs parsed into valid JSON |
| `agreement` | match with gold (accuracy / Macro F1 / Cohen's κ) |
| `label_distribution` | detects bias toward one label |
| `uncertain_rate` | too high = vague criteria; too low = guessing |
| `confidence_mean` | compare with agreement to spot confident errors |
| `avg_output_tokens` | cost per sample |

```python
from collections import Counter
from dataclasses import dataclass

@dataclass
class PromptEvalResult:
    prompt_version: str
    n_samples: int
    parse_success_rate: float
    confidence_mean: float
    label_distribution: dict
    uncertain_rate: float
    avg_output_tokens: int

def evaluate_prompt(prompt_fn, samples, call_llm, label_field="label"):
    """call_llm(prompt) -> (raw_text, output_tokens).
    Model name/version comes from project config - never hardcoded here."""
    labels, confs, parse_failures, total_tokens = [], [], 0, 0
    for s in samples:
        raw, out_tokens = call_llm(prompt_fn(s["text"]))
        total_tokens += out_tokens
        try:
            data = json.loads(raw)
            labels.append(data.get(label_field, "unknown"))
            confs.append(float(data.get("confidence", 0)))
        except (json.JSONDecodeError, ValueError):
            parse_failures += 1
            labels.append("parse_error")
            confs.append(0.0)
    n = len(samples)
    return PromptEvalResult(
        prompt_version="v1",
        n_samples=n,
        parse_success_rate=(n - parse_failures) / n,
        confidence_mean=sum(confs) / n,
        label_distribution=dict(Counter(labels)),
        uncertain_rate=labels.count("uncertain") / n,
        avg_output_tokens=total_tokens // n,
    )
```
Change **one** thing per version (add an example, tighten schema, fix a criterion) and re-measure; keep it only if the metric improves (keep/discard as in `ponytail-vi`'s experiment loop).

## 10. Writing SKILL.md files (Anthropic skill best practices)
- Fewer, ranked rules: instruction following degrades as the number of simultaneous instructions grows and favours earlier ones (IFScale, arXiv:2507.11538). Put the most important rules first, repeat the critical one at the end of long prompts, and move checkable rules into scripts or hooks.
- Long inputs: performance drops for information in the middle of long contexts and as input grows (Liu et al., TACL 2024; Chroma Context Rot 2025). Extract quotes first, then answer from the quotes; load only the references needed.
- Give an explicit way out ("không đủ thông tin", [TBD]); accuracy-only scoring rewards guessing (Kalai et al., arXiv:2509.04664). In evals, score abstention above a wrong answer.
- Body < 500 lines; only metadata is preloaded, SKILL.md loads when relevant, bundled files cost nothing until read -> put scripts in `scripts/`, long material in `references/` (one level deep).
- Assume the model is already smart; cut anything it already knows. Every paragraph must justify its tokens.
- `description`: third person, what + when, specific trigger terms (include the Vietnamese phrases users actually type), ≤ 1024 chars.
- Deterministic operations -> bundled scripts ("Run X"), not prose.
- One rule per line, each tied to the real failure that motivated it, so a wrong behaviour maps to one editable line.
- Instructions in English; keep Vietnamese examples and cue lists verbatim (§2).
- Write ≥ 3 test prompts before polishing; check the skill triggers and behaves on them.

- Before writing or pruning a description, AGENTS.md or rules file, choosing model- versus user-invoked, or linking skills to each other, read `references/writing-for-agents.md` (context load, one trigger per branch, invocation flag, Skill-tool dependencies, completion criteria).

### 10b. Improving prompts and skills from eval failures (self-improvement loop)
Treat the prompt or skill set as the optimisation target, with the evaluator kept outside it (Weng 2026, "Harness Engineering for Self-Improvement"; Self-Harness and AHE, both 2026):
1. Weakness mining: cluster the failing eval cases (wrong route, tie, parse error) and edit only for a cluster, never for one case.
2. Bounded edit: one small edit per cluster to an explicit surface (a description phrase, one rule line); limits such as description ≤ 1024 bytes stay fixed.
3. Falsifiable prediction: write down which cases the edit should fix and which must not move, then check exactly that.
4. Held-in plus held-out: rerun the failing cases and a fresh set written by an evaluator who has not seen earlier rounds; keep the edit only if fixed cases pass and nothing regresses.
5. Edit log: keep every edit with its prediction, result and kept or reverted, including failed attempts, so later rounds do not repeat them.
The evaluator, its test sets, permissions and safety rules are never edited by the loop that is being scored; a model that writes its own tests can game them.

## 11. Anti-patterns
| Avoid | Do |
|---|---|
| "Analyse this text" | Exact label set + criteria |
| No format constraint | JSON schema, JSON mode if available |
| Many tasks in one prompt | One task per prompt, chain if needed |
| Few-shot without hard cases | ≥ 1 sarcasm/negation/ambiguous example |
| `temperature=1` for classification | `temperature=0` |
| Parsing without try/except | Catch, keep raw, count failures |
| Tuning by feel | Fixed test set, one variable per change, baseline beside it |
| Model name hardcoded in prompt/skill | Read from project config |

## 12. Self-check before delivery
- [ ] System prompt has role + rules + output contract?
- [ ] Valid values listed for every field?
- [ ] ≥ 3 few-shot with ≥ 1 hard case?
- [ ] `temperature=0` for classification?
- [ ] Parse with try/except + failure counting?
- [ ] Measured on ≥ 20 samples, beside a baseline, before real use?
- [ ] Input data wrapped in tags to separate it from instructions?

**Expected output:** complete prompt template (system + user), few-shot with hard cases, defensive parse code, and a short rationale per design decision.

## Production prompts don't live in this skill
A project's label schema, taxonomy and annotation guideline are **production artifacts** - keep them in the project repo (e.g. `prompts/`, `docs/ANNOTATION_PROTOCOL.md`) and read them there. A copy in a skill drifts from the running version - the hardest bug to spot.
