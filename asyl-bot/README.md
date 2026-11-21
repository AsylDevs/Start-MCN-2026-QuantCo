# Claim to Fame bot

Plays every QuantCo "Claim to Fame" round automatically: waits for the round,
fetches the key, decrypts the case, asks an LLM to judge every invoice line,
converts that belief into a charge price `a` and acceptance limit `b`, submits.

## Setup (once)

```powershell
pip install requests openai pypdf pyzipper pillow
```

1. Register the team on the platform and copy the **team API key**.
2. Download the Drive `Cases` folder and put the `case_XXX.zip` files in `cases\` next to `bot.py`.
3. Set keys in the terminal that runs the bot:

```powershell
$env:TEAM_API_KEY = "..."
$env:OPENAI_API_KEY = "..."
```

## Run

```powershell
python bot.py test     # full flow against test game 0 (stores nothing)
python bot.py run      # leave this running until the end: plays every round
```

Only one team member should run it: later submissions overwrite earlier ones.
Everything per round (game info, key, decrypted case, LLM output, what was sent)
is saved in `runs\`.

`python bot.py offline case.zip <key>` analyses a case without submitting.

## Method (for the write-up)

For each line the LLM returns P(covered), P(related) and a 10/50/90 % range for the
net unit price an expert would accept; the bot turns that into a gross line total
(quantity × unit × (1 + VAT)) and models the secret threshold as
t = 0 with prob. 1 − p_valid, otherwise LogNormal(median, σ from the range).

* **Insurer, b:** accepting costs a; rejecting costs 1.5a if fair, 0 if fraud.
  Reject iff P(fraud | a) > 1/3, so b is the quantile q = (p_valid − 2/3)/p_valid
  of t, and b = 0 when p_valid ≤ 2/3.
* **Handyman, a:** a fair charge always pays (1.5× if wrongly rejected), an
  inflated one usually pays nothing, so a = argmax a·P(t ≥ a). Lines judged
  invalid (p_valid < 0.5) are charged 0 (set `HONEST=0` to charge them anyway).
* **Latency:** a fast model (gpt-4.1-mini) and the main model (gpt-4.1) run in
  parallel; the fast answer is submitted first as a safety net and the main
  answer overwrites it if it lands before the deadline.

Tuning knobs: `MODEL_MAIN`, `MODEL_FAST`, `HONEST`, and the constants at the top
of `pricing.py`. Tests: `python -m pytest -q`.
