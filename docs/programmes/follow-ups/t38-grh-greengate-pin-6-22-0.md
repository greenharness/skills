+++
type = "task"
mode = "afk"
status = "open"
blocked_by = []
repos = ["grh"]
+++
# Move grh's greengate pin from 4.11.0 to 6.22.0 or later

## Question

The skills now call `greengate ci wait`, which first ships in greengate
6.22.0. grh's greengate pin is 4.11.0, so a machine set up by grh alone lacks
the command. Move grh's greengate pin to 6.22.0 or a later release, then check
that `greengate ci wait` is present after `grh install greengate`.

## Look at

- grh's greengate pin, where it is compiled or declared.
- greengate's release notes for 6.22.0: the `ci wait` command.
- The skills calls to `greengate ci wait`, to confirm the command they need.

## Answer looks like

- grh pins greengate to 6.22.0 or later in a merged PR, released through
  grh's `tag-release` path.
- After `grh install greengate`, `greengate ci wait --help` runs on the
  installed binary.
