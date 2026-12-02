
---
name: create-pr
description: Create a feature branch, commit changes, push to GitHub and open a pull request.
---

# Create Pull Request

When invoked, perform this complete workflow:

1. Inspect git status and current branch.
2. Check the GitHub remote.
3. Never commit directly to main or master.
4. If currently on main/master, create a feature branch ask user for a name.
5. Use a descriptive branch name such as:
   feat/user-authentication
   fix/login-validation
   refactor/database-layer
6. Review all changed files.
7. Never commit .env, secrets, credentials,
   API keys, or virtual environments.
8. Run relevant tests and lint checks.
9. If tests fail, fix them or report the failure.
   Do not create a PR with failing tests.
10. Stage only relevant files.
11. Generate a conventional commit message.
12. Commit the changes.
13. Push the feature branch to origin.
14. Create a GitHub PR using:

    gh pr create --base main \
      --title "PR title" \
      --body "## Summary
      - Describe changes

      ## Tests
      - Describe tests executed"

15. Return the PR URL.

If authentication, permissions, or any operation fails,
explain the issue instead of claiming success.

Do not merge the PR automatically.
