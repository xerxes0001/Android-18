# GitHub publishing checklist and project blurb

This file holds ready-to-paste GitHub metadata and the exact publish commands. The
repository itself is self-contained; publishing only needs a GitHub repository URL
and authentication on the machine doing the push.

## Suggested repository settings

- **Repository name:** `ovis-sentry`
- **Visibility:** public (or private if you prefer while reviewing)
- **Description (≤350 chars):**

  > OVIS-1: compact ~300 mm sentry-pod engineering package — parametric CAD/STL/STEP,
  > ESP32-S3 firmware source, safety-first Python simulator and build docs. CAD/source and
  > host simulation verified; firmware uncompiled and all physical tests unrun.

- **Topics:** `esp32-s3`, `robotics`, `sentry-turret`, `cadquery`, `cad`, `stl`, `step`,
  `3d-printing`, `python`, `simulation`, `open-source-hardware`
- **Suggested pinned/profile blurb:**

  > OVIS-1 is a safety-first compact sentry-pod package: 300 mm stationary baseline plus a
  > Phase-2 walking subsystem, with parametric CAD, printable STL/STEP, ESP32-S3 firmware
  > source, and a deterministic host simulation. Verified honestly: CAD/host checks pass;
  > firmware is uncompiled and the physical build is still unrun.

Do not describe the firmware, printing, safety hardware or walking as tested until the
checks in `OPEN_ISSUES.md` have actually been run.

## Option A — GitHub CLI (run from the repository root after `gh auth login`)

```bash
gh repo create ovis-sentry --public --source=. --remote=origin --push \
  --description "OVIS-1: compact ~300 mm sentry-pod engineering package — parametric CAD/STL/STEP, ESP32-S3 firmware source, safety-first Python simulator and build docs. CAD/source and host simulation verified; firmware uncompiled and all physical tests unrun."

gh repo edit --add-topic esp32-s3 --add-topic robotics --add-topic sentry-turret \
  --add-topic cadquery --add-topic cad --add-topic stl --add-topic step \
  --add-topic 3d-printing --add-topic python --add-topic simulation \
  --add-topic open-source-hardware
```

## Option B — plain git (after creating an empty repository in the GitHub web UI)

```bash
# Replace <github-username> with your GitHub handle.
git remote add origin git@github.com:<github-username>/ovis-sentry.git
git branch -M main          # optional; GitHub's default branch name is usually main
git push -u origin main
```

For HTTPS instead of SSH:

```bash
git remote add origin https://github.com/<github-username>/ovis-sentry.git
git push -u origin master   # or main if you renamed the branch
```

After pushing, confirm the README renders, the repo **About** description/topics are set,
and optionally pin the repository on your GitHub profile.
