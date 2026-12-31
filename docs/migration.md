# Moving to the GovKit command names

Use the following equivalents for active prompts and automation. Keep historical records, stable scenario IDs, existing feature folders and decision records intact. No feature conversion is required.

| Previous command | Public command |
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

## Test results from a connected graph in v1.2.0

With a Product Definition Graph connected, `govkit-feature-refine`, `govkit-feature-slice` and
`govkit-map-render` can show which scenarios pass and which customer problems they serve. Nothing to convert:
without a graph all three work as before, and results never change a score, a release tag or an approval.

## Development Tokens are retired in v1.1.0

`govkit-feature-readiness` no longer writes `.govkit/tokens/<feature-key>.json`. It reports whether the package
is ready and, on a separate line, whether a recorded approval still holds, read at that moment.

- **Nothing to convert.** No GovKit command, check or pipeline passes or fails because of a token. You can
  delete the `.govkit/tokens/` folder.
- **If a script of yours reads those files,** run `govkit verify-authority` for the approval instead.
- **To keep a record,** ask the skill to save its readiness report. It is never proof of approval.

## Choose an installation

The ten commands are public starting with v1.0.0. Future specification changes
will ship here. The original combined AIPOS distribution is scheduled to become
private in a separate step. No visibility change is required for this release.

- **Specification users** can use the [public marketplace](../README.md#install) now.
  Save the previous source, scope and version first. Try a separate Claude Code
  profile if you still need the original combined plugin. Keep one active provider
  per workflow in any shared profile.
- **Combined or managed installations** should stay on their current source
  until the maintainer announces the coordinated switch. A public installation
  does not replace discovery or business case tools.
- **Preparation checkout users** can keep the trial profile separate. Use a clean
  profile for the public URL so a local marketplace with the same name cannot mask it.

## Update and recover

For a direct public install, check the release notes and your auto-update settings.
To refresh manually, run the following at the original scope and start a fresh session.

```bash
claude plugin marketplace update govkit-specs
claude plugin update govkit-specs@govkit-specs --scope user
claude plugin list --json
```

Verify the version and try the [cancellation example](cancel-order.md) before writing
project files. On failure, disable the new provider and restore your previous profile
or a reviewed checkout of the last working tag as a local marketplace in a clean
profile. Restart and recheck the version. Keep existing approvals and project files.
If an old private source is unavailable, use the public installation for specification
work and contact your administrator for access to the remaining tools.

Upgrading the GovKit CLI leaves an installed `govkit-setup` project copy in place.
[Preview the refresh and preserve local edits](https://github.com/Accelerated-Innovation/governed-ai-delivery/blob/main/docs/GUIDED_SETUP.md#refresh-or-remove-the-setup-skill).
For public installation problems, [open an issue](https://github.com/Accelerated-Innovation/govkit-spec-plugins/issues)
with the version and a sanitized reproduction. Keep private data out of the report.

The delivery metrics event envelope retains the legacy `aipos-metrics-emit/1.0.0` producer identifier for reader compatibility. It is independent of the plugin version.

See [installation](../README.md) and the [cancellation example](cancel-order.md).
