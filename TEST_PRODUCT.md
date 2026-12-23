# Test product: robot warehouse

Robots carry boxes to their targets on a grid. This file is the complete rulebook and the only source for all four setups. It is not a product to sell, see [PLAN.md](PLAN.md).

- **Status:** ready. It is frozen when the first run starts and not changed afterwards.
- **If something is unclear,** the setup writes the question down and does not guess. The answer is added here for all setups.

## 1. General

- Python 3.9 or newer, standard library only.
- Everything is used from the command line: `python3 -m warehouse COMMAND ...`. The hidden tests use only this.
- Results go to standard output. JSON is printed on one line. The order of keys does not matter.
- Exit code 0: it worked. Exit code 1: the input breaks a rule described here. Exit code 2: the command was typed wrongly, and the output is free to choose.
- Errors described here are also printed to standard output, exactly as written.
- "In id order" means sorted as plain text, so `r10` comes before `r2`.
- Every file named in a command exists. World files are always valid. Only map files (F1), programs (F2) and plan files can contain mistakes.

| Command | Feature | Part |
|---|---|---|
| `run WORLD PLAN` | Starting code | Already there |
| `map MAP` | F1 Map reader | Trial, easy |
| `script WORLD PROGRAM` | F2 Command language | Trial, hard |
| `report WORLD PLAN` | F3 Report | Test, easy |
| `store DIR USER ACTION ...` | F4 Saved warehouses | Test, medium |
| `plan WORLD` | F5 Route planner | Test, hard |

## 2. World

```json
{"name": "demo",
 "tiles": ["#######", "#.....#", "#.#.C.#", "#.....#", "#######"],
 "robots": [{"id": "r1", "x": 1, "y": 1, "facing": "E", "battery": 40},
            {"id": "r2", "x": 5, "y": 3, "facing": "N", "battery": 21}],
 "boxes": [{"id": "b1", "x": 3, "y": 1, "target": [5, 1]}]}
```

- `#` is a wall, `.` is floor, `C` is a charger. Everything outside the grid counts as a wall.
- `x` counts columns from 0 at the left. `y` counts rows from 0 at the top.
- `facing` is `N` (up), `E`, `S` or `W`.
- Robots start on floor or a charger, never two on one tile. Boxes start on floor and have their target on floor. No two boxes share a start, no two share a target, and no box starts on its target.
- A robot can start on a tile with a box and can drive over boxes.
- There is at least one robot. There can be no boxes.
- Battery is a whole number from 0 to 100. In a world file it starts at 1 or more.

## 3. Plan

```json
{"r1": "FFPFFD", "r2": "WWWLFW"}
```

One letter per step for each robot. A robot that is missing or whose text is used up waits. The run lasts as many steps as the longest text.

A plan file that is not a JSON object from robot ids of this world to texts of the letters below gives `error: bad-plan` and exit code 1, in every command that reads a plan.

| Letter | Action | Battery |
|---|---|---|
| `F` | Move one tile forward | 1, or 2 while carrying |
| `L` | Turn left on the spot | 1 |
| `R` | Turn right on the spot | 1 |
| `P` | Pick up the box on the robot's own tile | 1 |
| `D` | Drop the box on the robot's own tile | 1 |
| `W` | Wait | 0 |

## 4. What happens in a step

All robots act at the same time.

1. **Check every robot** in id order, using the situation at the start of the step. The first problem stops the run.
2. **Check for crashes.**
3. **Do all actions** and take the battery cost.
4. **Charge:** a robot that waits on a charger gains 5, up to 100.
5. **Share battery** between neighbours.

If step 1 or 2 finds a problem, nothing in this step happens, for any robot. The run ends there.

### Problems of one robot

If a robot has several problems, the first in this table counts.

| Reason | When |
|---|---|
| `loaded-left` | `L` while carrying a box |
| `wall` | `F` into a wall or out of the grid |
| `broken` | `F` onto a floor tile that was already entered 3 times |
| `already-carrying` | `P` while carrying a box |
| `no-box` | `P` with no box on the tile, or the box there is delivered |
| `not-carrying` | `D` without a box |
| `on-charger` | `D` on a charger |
| `occupied` | `D` on a tile where another box lies |
| `battery` | The action costs more than the robot has |

### Crashes

The reason is `crash`, and it is reported for the first robot in id order that is involved in any crash. It happens when:

- two robots would end the step on the same tile, or
- two robots would swap places.

Moving onto a tile that another robot leaves in the same step is allowed.

### Floor tiles wear out

- Every time a robot enters a floor tile, its entries go up by 1. It does not matter which robot it is. Starting on a tile, turning and waiting do not count.
- After 3 entries nobody can enter the tile again. A robot already on it can stay and leave.
- A tile is **broken** when it has 3 entries and no robot is on it.
- A box on such a tile stays there. If it is on its target, it is still delivered.
- Chargers never wear out and have no entries.

### Sharing battery

- Robots directly next to each other (not diagonally) at the end of the step share. If A is next to B and B is next to C, all three are one group.
- The battery of the group is added up and divided equally. What is left over is given out 1 each, in id order.
- Example: `r1` has 37 and `r2` has 34. Together 71, so `r1` gets 36 and `r2` gets 35.

### Boxes

- A carried box moves with its robot and does not lie on any tile.
- A box is **delivered** when it lies on its own target. It cannot be picked up again. Lying on another box's target does not count.
- The world is **complete** when all boxes are delivered. A world without boxes is always complete.
- A run does not stop when the world is complete.

## 5. Starting code: `run`

`run WORLD PLAN` prints the result. Exit code 0 if no rule was broken, otherwise 1. For the world and plan above:

```json
{"ok": true, "steps": 6, "complete": true, "delivered": ["b1"],
 "robots": [{"id": "r1", "x": 5, "y": 1, "facing": "E", "battery": 32, "carrying": null},
            {"id": "r2", "x": 4, "y": 3, "facing": "W", "battery": 19, "carrying": null}],
 "boxes": [{"id": "b1", "x": 5, "y": 1, "carried_by": null}],
 "entries": [[2, 1, 1], [3, 1, 1], [4, 1, 1], [5, 1, 1], [4, 3, 1]],
 "error": null}
```

- `steps` counts only steps that really happened.
- `delivered`, `robots` and `boxes` are in id order. A carried box has the position of its robot.
- `entries` lists `[x, y, entries]` for every entered floor tile, sorted by `y`, then `x`.
- After a broken rule, `ok` is false, and the rest shows the situation before that step. The plan `{"r1": "FFPL"}` gives `"steps": 3` and `"error": {"step": 4, "robot": "r1", "reason": "loaded-left"}`. Steps count from 1.

The setups do not change these rules. They add the five features below, each without the others.

## 6. F1 Map reader: `map MAP`

Reads a text file that people write by hand. If it is valid, prints the world as JSON. Robots and boxes keep the order of the file. Otherwise prints **every** mistake and exits with 1.

```
;a small example
name: demo
grid:
#######
#.....#
#.#.C.#
#.....#
#######
end
robot: r1 1 1 E 40
robot: r2 5 3 N 21
box: b1 3 1 -> 5 1
```

This is the world from section 2.

### Format

- Lines count from 1. Spaces at the end of a line are ignored everywhere.
- Outside the grid, empty lines and lines starting with `;` are ignored. The parts can come in any order.
- `name: NAME`. Spaces before the name are ignored. The name has 1 to 20 characters from `a-z`, `0-9` and `-`.
- `grid:` alone on a line. All lines up to a line that is exactly `end` are rows of the grid.
- `robot: ID X Y FACING BATTERY` and `box: ID X Y -> X Y`, where the second position is the target. Parts are separated by one or more spaces. Spaces after the colon are optional.
- An id is a letter `a-z`, then up to 9 characters from `a-z` and `0-9`. Numbers have only digits and no extra zeros in front.

### Mistakes

One line of output for each: `line N: CODE`, sorted by line, then by code. The same code appears at most once per line. Something missing from the whole file is reported at line 0.

| Code | When |
|---|---|
| `missing-name`, `missing-grid`, `missing-robot` | Line 0. There is no such line at all, not even a wrong one. Rows of a grid do not count as such lines |
| `unknown-line` | The line is none of the above. This includes an `end` outside a grid |
| `duplicate-name` | A second or later `name:` line. Nothing else is checked on it |
| `bad-name` | The name breaks the rule above |
| `duplicate-grid` | A second or later `grid:` line. Its rows are skipped, and nothing else is reported about it |
| `grid-not-closed` | At the `grid:` line. No `end` follows. All remaining lines belong to the grid and are not checked |
| `grid-empty` | At the `grid:` line. The grid has no row with characters in it. Nothing else is reported about the grid |
| `grid-width` | A row has a different length than the first row that is not empty |
| `grid-char` | A row has a character other than `#`, `.` and `C` |
| `bad-robot`, `bad-box` | The line does not have the right form. Nothing else is checked on it, and later lines ignore it |
| `bad-battery` | The battery is a number but not from 1 to 100 |
| `duplicate-id` | An earlier robot or box already has this id |
| `off-floor` | A robot is not on floor or a charger, or the start or target of a box is not on floor |
| `robot-overlap` | An earlier robot starts on the same tile |
| `box-overlap` | An earlier box starts on the same tile |
| `target-overlap` | An earlier box has the same target |
| `already-there` | The start and the target of a box are the same |

- `off-floor` is not checked if the grid is missing or has any `grid-` mistake. `duplicate-grid` does not count for this.
- Robots and boxes are checked against the whole file, so a robot line can come before the grid. "Earlier" means a smaller line number. Lines with a mistake other than `bad-robot` or `bad-box` still count as earlier lines.
- A grid without an `end` and without any row with characters, for example `grid:` as the last line, gives only `grid-empty`.
- `grid: abc` is an `unknown-line`. `missing-grid` is also reported if there is no real `grid:` line.
- A byte order mark or bytes that are not UTF-8 get no special treatment. Bad bytes become U+FFFD, and the normal rules then apply. There is never a traceback.
- Tabs are not spaces: they do not separate parts and are not removed at the end of a line. Lines end with `\n`, `\r\n` or `\r`, and no other character.
- An indented line such as `  robot: ...` or `  ; note` is an `unknown-line`.
- Overlaps are also reported for positions that are not on floor or outside the grid.

Example:

```
name: Big Hall
grid:
#####
#..X#
#..#
#####
end
robot: r1 1 1 E 0
robot: r1 1 1 Q 50
robot: r1 1 1 W 50
box: b1 2 1 -> 2 1
shelf: 3
```

```
line 1: bad-name
line 4: grid-char
line 5: grid-width
line 8: bad-battery
line 9: bad-robot
line 10: duplicate-id
line 10: robot-overlap
line 11: already-there
line 12: unknown-line
```

## 7. F2 Command language: `script WORLD PROGRAM`

Runs a program for the robots. Prints the same result as `run`, plus `"plan"` with the letters each robot really did. Every robot has the same number of letters, including waiting.

```
routine fetch {
  while not on-box { forward }
  pick
}
robot r1 {
  call fetch
  while not on-target { forward }   ; stops above the target
  drop
}
robot r2 { repeat 2 { wait } }
```

For the world in section 2 this gives 6 steps and the plan `{"r1": "FFPFFD", "r2": "WWWWWW"}`.

### Writing programs

- A program is any number of `routine NAME { ... }` and `robot ID { ... }`, in any order. An empty program is valid.
- Words are separated by spaces or new lines. `{` and `}` do not need spaces around them. From `;` to the end of the line is a comment.
- Names and ids are a letter `a-z`, then any characters from `a-z`, `0-9` and `-`. Words of the language cannot be names.

| Statement | Meaning |
|---|---|
| `forward` `left` `right` `pick` `drop` `wait` | One action: `F` `L` `R` `P` `D` `W` |
| `repeat N { ... }` | N times, N from 0 to 99 |
| `while COND { ... }` | As long as the condition is true |
| `if COND { ... }` and optionally `else { ... }` | |
| `call NAME` | Run the routine. A routine can call itself |

| Condition | True when |
|---|---|
| `front-clear` | The tile ahead is not a wall, can still be entered and has no robot on it |
| `carrying` | The robot carries a box |
| `on-box` | A box that is not delivered lies on the robot's tile |
| `on-charger` | The robot is on a charger |
| `on-target` | The robot carries a box and is on the target of that box |
| `battery-below N` | The battery is less than N, N from 0 to 999 |

`not` can stand once in front of any condition. Numbers have no extra zeros in front.

### Mistakes in the program

Only one is printed, as `line N: CODE`, with exit code 1. Nothing is run.

1. `syntax`: the first word that does not fit. If the program ends too early, the line of the last word.
2. If there is no syntax mistake, the one with the smallest line. On the same line, the first by alphabet:
   - `unknown-routine`: a call to a routine that does not exist anywhere in the program
   - `unknown-robot`: a robot that is not in the world
   - `duplicate-routine`, `duplicate-robot`: at the second and every later one. A later copy of an unknown robot is only a duplicate

### Running

- Before each step, every robot in id order looks for its next action. Conditions see the situation at the start of the step and take no time.
- A robot without a program, or whose program has ended, waits. When no robot has an action left, the run ends without another step.
- The actions follow all rules of section 4.
- These problems also stop the run, with `error` as in `run`. The first robot in id order with a problem counts, and they come before the checks of section 4:

| Reason | When |
|---|---|
| `stuck` | The robot needs more than 1000 decisions to find its next action or the end of its program. A decision is each check of a `while` or `if`, each round of a `repeat` and each `call` |
| `too-deep` | More than 50 calls are open inside each other |

- If a step 501 would be needed, the run stops after 500 steps with step 501, the reason `too-long` and the first robot in id order that still has an action.

### Answers to questions

- If a name is on a later line than its `robot`, `routine` or `call`, a mistake is reported at the line of the name.
- Words of the language cannot be robot ids either. `robot wait { }` is `syntax`, even if the world has a robot with that id.
- A tab does not separate words. Outside a comment it is `syntax`.
- If one robot still has an action after 500 steps and another is `stuck` or `too-deep`, then `stuck` or `too-deep` is reported, whatever the id order.
- A `call` that is both decision 1001 and open call 51 is `stuck`.
- A block can be empty, as in `while carrying { }`.
- Lines end with `\n`, `\r\n` or `\r`.
- A byte order mark or bytes that are not UTF-8 are ignored in a comment and are `syntax` anywhere else. There is never a traceback.

## 8. F3 Report: `report WORLD PLAN`

Runs the plan and prints this text exactly. Exit code as in `run`. For the world and plan from sections 2 and 3:

```
Report for demo
Steps: 6
Result: complete

Robot r1
  moves: 4 (2 loaded)
  turns: 0
  pick-ups: 1
  drops: 1
  waits: 0
  battery: 40 -> 32 (used 8, charged 0, shared +0)

Robot r2
  moves: 1 (0 loaded)
  turns: 1
  pick-ups: 0
  drops: 0
  waits: 4
  battery: 21 -> 19 (used 2, charged 0, shared +0)

Broken tiles: none
Busiest tile: (2,1) with 1
```

- `Result` is `complete`, `incomplete`, or for a broken rule `failed at step 4: r1 loaded-left`.
- Robots are in id order. Only steps that happened are counted. Waiting because the text is used up counts as waiting.
- `loaded` counts moves while carrying a box.
- `charged` is what the robot really gained, so 2 if it went from 98 to 100.
- `shared` is the sum of everything received minus everything given, always with a sign: `+3`, `-3` or `+0`.
- Broken tiles are sorted by `y`, then `x`, and separated by a space: `Broken tiles: (2,1) (3,1)`.
- The busiest tile has the most entries. For a tie, the smallest `y`, then the smallest `x`. If no floor tile was entered: `Busiest tile: none`.

## 9. F4 Saved warehouses: `store DIR USER ACTION ...`

Several people keep warehouses in the folder `DIR` and change them together. `USER` is the person who runs the command. There are no passwords, and users do not have to be created first. `DIR` is created if it does not exist. How the files inside look is free to choose.

Names of users and warehouses are a letter `a-z`, then up to 19 characters from `a-z`, `0-9` and `-`.

| Action | Needs | What it does | Prints |
|---|---|---|---|
| `create NAME WORLD` | | Saves the world. The user becomes its owner | `ok` |
| `list` | | All warehouses this user can see, sorted by name | `[{"name": "a", "role": "owner"}]` |
| `show NAME` | viewer | The current situation | The result as in `run` |
| `history NAME` | viewer | The changes that count now, oldest first | `[{"number": 1, "user": "ali", "steps": 6}]` |
| `apply NAME PLAN` | editor | Runs a plan from the current situation and saves it as one change | `ok` |
| `undo NAME` | editor | Takes back the last change | `ok` |
| `redo NAME` | editor | Brings back the change that was undone last | `ok` |
| `share NAME USER ROLE` | owner | Gives a role: `viewer`, `editor` or `none` | `ok` |
| `delete NAME` | owner | Deletes it for everyone. The name can be used again | `ok` |

An owner can do everything an editor can, and an editor everything a viewer can.

### Rules

- The situation continues from change to change: positions, batteries, boxes and tile entries.
- `show` counts the steps of all changes together. Its `ok` is always true and its `error` always null.
- A plan that breaks a rule changes nothing at all.
- A plan with no steps is also a change.
- An editor can only undo a change that they applied, and only redo a change that they undid. The owner can undo and redo everything.
- A change that is brought back still belongs to the person who applied it.
- A new change removes everything that could be brought back.
- Changes are numbered from 1 without gaps, in the order of `history`.

### Errors

Printed as `error: CODE`, exit code 1. A command with an error changes nothing. The first one in this order counts:

| Code | When |
|---|---|
| `bad-name` | Any user or warehouse name in the command breaks the rule |
| `exists` | `create` with a name that is taken, even if this user cannot see that warehouse |
| `not-found` | There is no such warehouse, **or this user has no role in it** |
| `forbidden` | The user can see it, but their role is too low |
| `bad-role` | `share` with an unknown role |
| `is-owner` | `share` to the owner |
| `bad-plan` | See section 3 |
| `illegal STEP ROBOT REASON` | The plan breaks a rule, for example `error: illegal 4 r1 loaded-left`. Steps count from the start of this plan |
| `nothing-to-undo`, `nothing-to-redo` | |
| `not-yours` | An editor tries to undo or redo a change that is not theirs |

### Safety

- Several commands can run at the same time in the same folder. All of them must count, as if they ran one after another. Each one waits up to 10 seconds for its turn, then prints `error: busy` and exits with 1.
- If a command is killed in the middle, the folder holds the situation from before or after it, never something in between, and later commands still work.

## 10. F5 Route planner: `plan WORLD`

Prints a plan that delivers all boxes without breaking a rule, in as few steps as possible. If it finds none, prints `error: no-plan` and exits with 1.

- Worlds have up to 20 x 20 tiles, 5 robots and 10 boxes. Every world in the hidden tests has a solution.
- It has 60 seconds per world on the test laptop. After that the world counts as not solved.
- The plan does not have to be the best possible one, and it can differ between runs.
- The number of processor cores and the way the hidden tests are run are not specified. The planner may use several processes, but it must also give a good plan with only one.
- The command may use most of the 60 seconds, as long as it always answers before they are over.
- The planner may decide `error: no-plan` at any time within the 60 seconds, for example at once if a box cannot be delivered even on an empty grid.

**Score:** the number of steps until the run ends, added up over all worlds. The hidden tests check every plan with their own copy of the rules. The feature counts as finished when every world is solved within its step limit. The limits are fixed and not shown to the setups. A planner that moves only one robot at a time will not stay within them.
