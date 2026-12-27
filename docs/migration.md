# Moving to the GovKit command names

Use the following equivalents for active prompts and automation. Keep historical records, stable scenario IDs, existing feature folders and decision records intact. No feature conversion is required.

| Previous command | Candidate command |
|---|---|
| `/aipos:aipos-epic-create` | `/govkit-specs:govkit-epic-create` |
| `/aipos:aipos-agent-contract` | `/govkit-specs:govkit-agent-contract` |
| `/aipos:aipos-feature-create` | `/govkit-specs:govkit-feature-create` |
| `/aipos:aipos-feature-refine` | `/govkit-specs:govkit-feature-refine` |
| `/aipos:aipos-workflow-create` | `/govkit-specs:govkit-workflow-create` |
| `/aipos:aipos-feature-slice` | `/govkit-specs:govkit-feature-slice` |
| `/aipos:aipos-map-render` | `/govkit-specs:govkit-map-render` |
| `/aipos:aipos-feature-readiness` | `/govkit-specs:govkit-feature-readiness` |
| `/aipos:aipos-synthetic-data` | `/govkit-specs:govkit-synthetic-data` |
| `/aipos:aipos-metrics-emit` | `/govkit-specs:govkit-metrics-emit` |

Use the public candidate in a clean profile during evaluation. Record the previous installation scope before switching. Keep a single active provider for each skill and check commands in a new session. Existing projects can start with their reviewed package.

The delivery metrics event envelope retains the legacy `aipos-metrics-emit/1.0.0` producer identifier for reader compatibility. It is independent of the plugin version.

See [installation](../README.md) and the [cancellation example](cancel-order.md).
