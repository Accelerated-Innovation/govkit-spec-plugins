# Contributing

Use a topic branch and open a pull request. Describe the user-visible change, the affected skills, how to reproduce it and what you tested. Use synthetic inputs and remove identifying details from screenshots, traces and logs.

## Review checklist

- Keep every runtime resource inside the plugin. Check paths from a clean installation.
- Review prompts, scripts, tool permissions and generated assets. Never commit credentials, local settings or customer material.
- Preserve previously reviewed behavior, stable references, file formats and explicit human decision points.
- Include regression tests and update the documentation. Increment the plugin version when packaged files change.
- Run the offline checks described on the candidate branch. Model calls require separate authorization and a budget.

Ask a maintainer to review the diff and validation results before merging. Publishing a change to the default branch can affect installations immediately. Keep releases and release tags immutable.
