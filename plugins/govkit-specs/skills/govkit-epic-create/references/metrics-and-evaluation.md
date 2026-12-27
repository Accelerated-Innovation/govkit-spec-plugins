# Epic measures and inherited criteria

Choose three to five measures that would change if the problem were solved. For each, identify the population, baseline and date, target and time horizon, measurement method and owner. Link an existing objective when supplied. Ask once for a missing number and keep unanswered values as TBD with an owner. Do not infer a target from a benchmark.

## Evaluation for generated behavior

Ask which failures would block release and which outcomes the team will monitor. Cover relevant task quality, grounding, unsafe actions, privacy, latency and cost. Name representative, difficult and previously failed cases. Identify the evidence source, who reviews it, the cadence and the release gate. Do not execute a paid evaluation or claim a result while drafting.

Use the following shape in `epic_eval_criteria.yaml`. This illustrative check is pending a decision about its threshold.

```yaml
evaluation_criteria:
  - id: EPIC-E1
    type: groundedness
    rule_link: "Each answer cites the applicable return policy"
    method: "Review cited passages against the supplied policy revision"
    data_source: "Reviewed return questions and policy excerpts"
    pass_threshold: "TBD"
    evidence: "Review report with question IDs and disagreements"
    owner: "QA lead"
    gate: blocking
    applies_to: all_features
```

Use stable IDs. Set the gate to `blocking` or `advisory`, and record `all_features` or the applicable subset. Mirror the criteria in the epic table, flag missing thresholds in Open Questions, and keep unresolved blocking criteria open. For each feature, carry only applicable criteria and their provenance into the feature template. Record any reviewed exception explicitly. The epic file and feature evaluation file have different schemas.
