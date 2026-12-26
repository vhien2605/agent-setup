# Increment discipline

## Addy: skills/incremental-implementation/SKILL.md, lines 115–145

### Rule 0.5: Scope Discipline

Touch only what the task requires.

Do NOT:
- "Clean up" code adjacent to your change
- Refactor imports in files you're not modifying
- Remove comments you don't fully understand
- Add features not in the spec because they "seem useful"
- Modernize syntax in files you're only reading

If you notice something worth improving outside your task scope, note it — don't fix it:

```
NOTICED BUT NOT TOUCHING:
- src/utils/format.ts has an unused import (unrelated to this task)
- The auth middleware could use better error messages (separate task)
→ Want me to create tasks for these?
```

### Rule 1: One Thing at a Time

Each increment changes one logical thing. Don't mix concerns:

**Bad:** One commit that adds a new component, refactors an existing one, and updates the build config.

**Good:** Three separate commits — one for each change.

### Rule 2: Keep It Compilable

After each increment, the project must build and existing tests must pass. Don't leave the codebase in a broken state between slices.

## Matt: skills/engineering/implement/SKILL.md, lines 7–13 (normalized pointer)

Implement the work described by the user in the spec or tickets.

If the user passes a ticket reference, fetch it (and its spec, if any) from the issue tracker and state its title before starting. If the reference is ambiguous, ask.

Load `sdlc-core-test-driven-development` at pre-agreed seams.

Run typechecking regularly, single test files regularly, and the full test suite once at the end.

**Local test policy:** "Existing tests must pass" and "the full test suite once at the end" are
met in `/sdlc-test`, not in the build. The build runs the tests that cover the changed code.

**Local authority/order:** The slice uses RED before production changes, then
minimal GREEN. Commit examples are intent guidance, not automatic permission.
No commits in a task that forbids them; checkpoint each independently verifiable slice.
