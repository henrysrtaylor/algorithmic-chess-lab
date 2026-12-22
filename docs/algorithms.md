# Algorithm overview

[Back to README](../README.md) | [Agent configuration](agent-configuration.md) |
[Results](results.md)

This guide describes how the built-in agents in this project choose moves.
They all use the same chess rules and legal-move generation, but differ in how
they decide which legal move to play.

## At a glance

| Agent | How it chooses a move |
| --- | --- |
| Random | Selects a legal move at random. |
| Greedy | Chooses the move with the best immediate material and terminal result. |
| Minimax | Searches future moves and evaluates the resulting positions. |
| MCTS | Samples possible continuations within a time budget. |
| LLM | Asks a language model to select from the current legal moves. |

## Random

The Random agent chooses uniformly from the current legal moves. Its seed can
make the sequence of choices repeatable. It does not evaluate the position or
look ahead.

## Greedy

The Greedy agent tries each legal move, evaluates the resulting position from
the current player's perspective, and chooses a move with the highest score.
Its evaluation prioritizes terminal results and material; tied moves are
selected randomly.

Because it looks only at the position immediately after its own move, it can
miss an opponent's reply, such as a recapture or a mating threat.

## Minimax

Minimax searches a tree of possible moves to a fixed depth. The side to move at
the root is the maximizing player: it tries to find the highest-scoring line.
The opponent is the minimizing player: it tries to find the lowest-scoring
line for the root player. This alternation models both players choosing
strong responses.

### Position evaluation

At the search horizon, the agent evaluates the board from the root player's
perspective. The current evaluation combines material, piece-square bonuses,
castling status, and pawn structure. Terminal wins and losses receive a much
larger score than ordinary positional advantages; draws score zero.

### Search depth

Depth is measured in plies, or half-moves. A depth of 5 searches five moves
total along each line, alternating between the players. Greater depth can see
further tactics, but increases the amount of search.

### Alpha-beta pruning

Alpha-beta pruning skips branches that cannot change the best choice found so
far. `alpha` tracks the best score the maximizing player can guarantee;
`beta` tracks the best score the minimizing player can guarantee. When
`alpha >= beta`, further moves in that branch cannot affect the final choice
and are skipped.

With the same depth and evaluation, pruning preserves the minimax result while
potentially examining fewer positions. It is controlled by the `pruning`
setting.

### Move ordering

Move ordering sorts legal moves before searching them. It does not decide that
a move is good; it tries likely-interesting moves earlier so alpha-beta can
discover useful bounds and prune more of the tree.

The current ordering heuristic adds priority for giving check, capturing a
valuable piece, and promoting. These are ordering bonuses, not the position
evaluation scores.

#### Captures

`board.is_capture(move)` identifies captures without pushing the move. The
ordering score uses the captured piece's value: a pawn is worth 1, a knight 3,
a bishop 3.5, a rook 5, and a queen 9. En passant is handled as capturing a
pawn because its destination square is empty. The heuristic does not yet
account for the value of the attacking piece.

#### Promotions

`move.promotion` identifies a promotion and its promoted piece type without
changing the board. The current heuristic adds a fixed promotion bonus of
1.5.

#### Checks, checkmate, and legality

`board.gives_check(move)` checks whether the move puts the opponent's king in
check; in `python-chess`, it temporarily pushes and pops the move. By contrast,
`board.is_into_check(move)` asks whether a move would leave the moving side's
own king in check, which makes the move illegal. The ordering heuristic checks
for check, not checkmate; minimax discovers checkmate during its normal search
when it examines the resulting position.

Move ordering is controlled by `move_ordering` and is most useful when
alpha-beta pruning is enabled. Its extra per-move work is a tradeoff: whether
it improves playing speed depends on how much searching it saves.

### Reported play experience

In informal real-game play, move ordering let me increase the search depth
from 4 to 5, and the agent seemed noticeably stronger. This is a personal
observation, not a controlled benchmark or a guarantee of stronger play in
every position. See [Results](results.md).

## Monte Carlo tree search (MCTS)

MCTS searches by repeatedly sampling continuations rather than exploring every
line to a fixed depth. In this implementation, it:

1. Selects a node in the search tree using UCB1, which balances promising
   results with exploring less-visited moves.
2. Expands a selected position by adding its legal moves as child positions.
3. Runs a random rollout for up to `max_rollout` plies, stopping earlier if
   the game ends.
4. Scores the rollout and backpropagates that result through the nodes visited.

Nodes generate and cache their legal-move lists on first access, not when
they are created. This avoids building lists for children that are never
expanded. Rollouts still generate moves from their own board positions.

With `decisive_moves` enabled (the default), the agent takes mate in one
before searching if available. Otherwise, when
the `time_s` search budget expires, it chooses the root child with the most
visits, breaking ties by highest average sampled score, then by child order.
Unvisited children are skipped. If no root child was visited, it chooses a
random legal move. Results are estimates, not an exhaustive search.

Choosing by visits can be less sensitive to a move receiving a high score from
just a few lucky rollouts. Visit counts also reflect the search's balance of
exploration and promising results, so they do not guarantee the strongest
move; the effect on playing strength needs to be measured.

## LLM

The LLM agent sends the current position, move history, and legal moves to a
configured model and asks it to choose a move. The legal moves are supplied as
an allowed set in a strict JSON response schema, and the result is validated
locally before being played. The model's choice is not a deterministic
search; it depends on the model response and requires the configured external
service.

## Choosing an agent

- Use Random as a simple baseline or for random play.
- Use Greedy for a lightweight agent that considers immediate material.
- Use Minimax when you want explicit, configurable lookahead.
- Use MCTS when you want a time-bounded search based on sampled continuations.
- Use the LLM agent to experiment with model-based move selection.

See [Agent configuration](agent-configuration.md) for settings and defaults,
and [Playing games](playing-games.md) for running agents.
