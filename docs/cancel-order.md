# Review an order cancellation

Use a disposable project and synthetic orders. Keep drafts in chat until you have chosen a destination. The following commands illustrate separate requests.

1. **Draft the behavior.** `/govkit-specs:govkit-feature-create A customer can cancel an order before shipment. Draft examples for an unshipped order and an order already shipped. Flag concurrent shipping and cancellation for review.`
2. **Resolve gaps.** `/govkit-specs:govkit-feature-refine Review the cancellation draft with Product, QA and Engineering. Ask who wins when a shipment starts while cancellation is pending. Stop at the summary checkpoint.`
3. **Choose a release.** After reviewers settle the race, ask `/govkit-specs:govkit-feature-slice What is the smallest complete cancellation flow? Identify prerequisites, exclusions and the exact scenarios. Propose the slice before writing tags.`
4. **Save only when requested.** Ask feature creation to save the agreed package in `features/cancel-order/`. Inspect `feature_source.md`, `acceptance.feature`, `nfrs.md` and any evaluation criteria. Keep stable Rule and scenario IDs. A later change to approved text needs its own review.
5. **Check readiness.** `/govkit-specs:govkit-feature-readiness Assess features/cancel-order/ and explain unresolved blockers.` The report says whether the package is ready. A person decides whether coding starts. A proposed slice or a map score cannot grant approval.

A useful negative case is an already shipped order. The specification should say what the customer sees and whether any cancellation or refund is attempted. Let the product owner decide that policy.
