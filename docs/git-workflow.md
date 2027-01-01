# Git Workflow

## Issues and branches

- Each feature has one issue and one feature branch.
- Assign the issue to yourself before starting work.
- Use `feature-<name>`, for example `feature-json-data-source`.
- GitHub assigns issue numbers automatically.

The project specification requires feature branches to be merged
into `main` through Pull Requests.

## Commit messages

Every commit message must start with the actual issue number.

Examples for issue #16:

- `#16 Add JSON document parsing`
- `#16 Support cyclic references`
- `#16 Add JSON plugin tests`

Each commit should contain a meaningful set of related changes.
An issue can have multiple commits.

## Pull Requests

Before opening a PR:
- Review your changes and run the relevant tests.
- Push your branch.
- Describe the implementation and test results.
- Request a teammate's review.

Use `Refs #16` to reference an issue.
Use `Closes #16` when the PR completes the issue.

Closing keywords automatically close issues when the PR is merged
into the repository's default branch, normally `main`.

## Closing and reopening issues

Close an issue when its acceptance criteria are met, tests pass,
the PR is reviewed and the changes are integrated into `main`.

Teammates should verify the merged functionality.
If a bug is found, reopen the original issue and create a
`bugfix-<name>` branch. Submit the tested fix through another PR.

## If develop is retained

The flow `feature → develop → main` is a team-specific departure
from the Trunk Based Development workflow required by the specification.

Use `Refs #16` in PRs targeting `develop`.
If `main` is the default branch, merging into `develop` does not
automatically close the issue.

Close the issue after integration into `main`, manually if necessary.