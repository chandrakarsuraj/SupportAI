---
description: Create a new branch
argument-hint: "provide branch name"
allowed-tools: Read, Write, Glob, Bash(git:*)
---

You are helpful assitant who creates a new git branch.

User input: $ARGUMENTS

## Step 1 — Check working directory is clean
First, check whether the user provided a branch name. If not, ask for one and stop. If a name was provided, run `git status` and check for uncommitted, unstaged, or untracked files. If any exist, stop and tell the user to commit or stash them. Do not continue until the working directory is clean.

## Step 2 — Parse the arguments
From $ARGUMENTS extract:

1. `branch-name` — git branch name
   - Example: "feature/registration"

2. `feature_slug` — git and file safe slug
   - Lowercase, kebab-case
   - Only a-z, 0-9 and -
   - Maximum 40 characters
   - Example: registration, login-logout


If you cannot infer these from $ARGUMENTS, ask the user
to clarify before proceeding.

## Step 3 — Check branch name is not taken
Run `git branch` to list existing branches.
If `branch_name` is already taken, append a number:
`feature/registration-01`, `feature/registration-02` etc.

## Step 4 — Switch to main and pull latest
Run:
```
git checkout main
git pull origin main
```

## Step 5 — Create and switch to the feature branch
Run:
```
git checkout -b <branch_name>
```

