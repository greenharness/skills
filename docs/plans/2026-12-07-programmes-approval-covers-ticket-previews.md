---
canonical: decisions:docs/plans/2026-12-07-programmes-approval-covers-ticket-previews.md
canonical-plan-id: p-01M9943DWX3ZP81DZ29MFWXGW3
phases: [3]
status: done
---
Part of "A programme's approval covers its tickets' previews" (decisions).
This repository carries Phase 3: worktree-task F7 lets a programme ticket
push its UI change with the PR evidence and no question, and its cold-load
failure branch asks nothing on a ticket.

## Code review
- skills: none — markdown only

## Implementation review

- round 1: approve-with-changes; fixed: step 0 no longer routes a ticket, legacy maps named, server kept until the push.
- delta: approve; deliberate: one rewrapped line runs past the paragraph width (cosmetic, keeps the reviewed tree).

## Verification

- `scripts/check.sh` exit 0 (it refused the first draft's ADR id; removed).
- `grep -rn 'no \`evidence:\` preview' parts` → no hits.
