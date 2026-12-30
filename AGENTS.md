# Working agreement

This is a standalone workflow evaluation project. Read README.md and PROJECT_STATE.md first. Retrieve only relevant source files. Treat a review candidate as a proposal until the owner accepts it.

- Keep target implementations separate from reference answers, reviewer judgments and defect labels.
- Use synthetic examples here. Keep real operational data, private prompts, names, credentials, access details and raw evidence outside the repository.
- Keep scoring deterministic and transparent. Do not treat a missing record as a verified success or a confirmed violation. Preserve all planned cases and critical gates.
- Run the tests and the synthetic check in the README after changing a contract or scoring rule. Update the method and project state with material findings, limitations and the next decision.
- Use a temporary review branch and a pull request for substantive changes. Obtain explicit owner approval before merging architectural changes. Testing against a live system requires its own authorization.
