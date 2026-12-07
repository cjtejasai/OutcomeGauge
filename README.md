# OutcomeGauge

**Problem:** teams cannot compare a model upgrade or local model to a hosted model based solely on response quality or token price. A workflow needs a correct disposition, appropriate escalation, latency and cost per correct result.

Inspired by YC's Winter 2027 [Own Your Intelligence](https://www.ycombinator.com/rfs/) request for startups. An independent, minimal implementation, not affiliated with or endorsed by YC.

## Run (Python 3.10+; no dependencies, keys or network)
```bash
python workflow_eval.py cases.json baseline.json candidate.json
python -m unittest -v
```

Provide your own labeled JSON cases and predictions. Each case has unique string `id`, `expected` (approve/reject/escalate), and optional description. A prediction has the matching ID, decision, nonnegative measured cost_usd and latency_ms. Missing predictions count against accuracy. Unknown IDs and invalid metrics are rejected. The report includes unsafe approvals, unnecessary escalations, missing responses, accuracy, cost per correct case and average completed-case latency.

The bundled examples are **synthetic**, including costs and latency, not measured model benchmarks. No financial decisions are executed and no model is called. The same schema can be adapted to non-financial human-reviewed business workflows. Replace sample labels with independently reviewed ground truth, separate test and tuning data, and track actual model/runtime costs before using results to influence adoption.

## Next steps
Add provider adapters with explicit consent, stratified evaluation, and a reviewable regression report for CI; use synthetic or rights-cleared data only. This is a minimal evaluation utility, not production approval logic.
