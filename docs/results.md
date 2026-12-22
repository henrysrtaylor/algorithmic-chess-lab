# Results

## General observations

Compared with the Connect 4 experiments in the
[previous work on Minimax, Q-Learning and MCTS](https://arxiv.org/abs/2405.16595),
chess is a much more complicated domain, with a larger and more varied set of
possible moves. The larger search space makes it harder to search deeply or run
enough simulations within the same local compute budget.

Some algorithms therefore appear weaker in chess than their Connect 4 versions
under comparable local resource constraints. Efficiency improvements to search,
board evaluation, and simulation are needed to make better use of that compute.

## Tournament and rematch results

I ran this small investigation for fun, not as a rigorous benchmark. Take
the results with a pinch of salt: the settings were tuned informally, and
there were too few games to draw firm conclusions about playing strength.

The round robin compares all five agents using their default settings at the
time of the run. Minimax went unbeaten, and LLM's quick win over MCTS prompted
four rematches with both agents playing each color twice. LLM stayed unbeaten
in those rematches, but the small sample is better treated as a reason to
review the games than as a definitive ranking.

The settings were chosen through informal games against a human player. Where
an agent had a search budget, the aim was to push depth or thinking time as far
as practical without making the pauses between moves disrupt the flow of play.
These were practical choices, not an exhaustive search for the best parameters
or a comparison at equal compute budgets.

### Five-agent round robin

Each pair played once with the defaults in effect for the run. Colors were
assigned by a seeded coin flip. Random vs. Greedy reached the 300-ply limit
and was recorded as unfinished, not a draw.

| Agent | Parameters used |
| --- | --- |
| Random | `seed=37` |
| Greedy | `seed=37` |
| Minimax | `depth=5`, `pruning=True`, `move_ordering=True`, `seed=37` |
| MCTS | `time_s=6`, `max_rollout=8`, `exploration_parameter=0.75`, `decisive_moves=True`, `seed=37` |
| LLM | `reasoning_effort="low"`, `max_completion_tokens=5000` |

| Agent | Wins | Losses | Draws | Unfinished |
| --- | ---: | ---: | ---: | ---: |
| Minimax | 4 | 0 | 0 | 0 |
| LLM | 3 | 1 | 0 | 0 |
| MCTS | 2 | 2 | 0 | 0 |
| Greedy | 0 | 3 | 0 | 1 |
| Random | 0 | 3 | 0 | 1 |

Minimax won all four games. MCTS beat Random and Greedy, but lost to Minimax
and LLM. LLM checkmated MCTS as Black in 20 plies.

### MCTS vs. LLM rematches

The agents used the same settings as in the round robin. Each played twice as
White and twice as Black.

| Agent | Parameters used |
| --- | --- |
| MCTS | `time_s=6`, `max_rollout=8`, `exploration_parameter=0.75`, `decisive_moves=True`, `seed=37` |
| LLM | `reasoning_effort="low"`, `max_completion_tokens=5000` |

| Game | White | Black | Result | Termination | Plies |
| --- | --- | --- | --- | --- | ---: |
| 1 | MCTS | LLM | 1/2-1/2 | Fivefold repetition | 201 |
| 2 | LLM | MCTS | 1-0 | Checkmate | 73 |
| 3 | MCTS | LLM | 0-1 | Checkmate | 120 |
| 4 | LLM | MCTS | 1/2-1/2 | Fivefold repetition | 82 |

LLM won once with each color and drew the other two games, scoring 3-1 on
points. This small sample favors LLM in this matchup, but does not establish
an overall strength ranking.

### What I expected

I expected Minimax to finish at or near the top. In principle, minimax finds
optimal play if it searches to terminal positions or has exact evaluations at
its cutoff. The depth-5 agent does neither, but it does look ahead and account
for strong replies. It finished unbeaten.

I expected Greedy and Random to finish at the bottom, with their game against
each other the most likely draw. Neither won a game, but their head-to-head
reached the move limit and was unfinished, not a draw.

### What surprised me

LLM played much better than I expected. It beat MCTS in the round robin and
went unbeaten across four rematches. That does not establish that LLM is
generally stronger, but it suggests that this MCTS implementation may need
further improvements to play well in chess.

I expected more from MCTS given its performance in my
[previous Connect 4 experiments](https://arxiv.org/abs/2405.16595). Chess has
more possible continuations, and even when each simulated move is cheap, longer
rollouts leave time for fewer tree iterations and fewer visits to promising
lines. Shorter rollouts allow more iterations, but often end before a win,
loss, or draw, so the search has to rely on a position estimate instead.
Increasing `time_s` is the simplest way to give the search more work to do,
but longer waits would disrupt the flow of a game against a human. The
`decisive_moves` check helps when there is a mate in one, but it does not
improve how the search evaluates other positions.

Ideally, more rollouts would reach an actual win, loss, or draw, as in the
Connect 4 experiments. A different approach is to estimate that outcome from
the position with a trained value network. The original AlphaGo combined
value estimates with rollouts; [AlphaGo Zero](https://doi.org/10.1038/nature24270)
used a network to evaluate positions without random rollouts.

## Agent-specific observations

### Minimax move ordering

In informal real-game play, move ordering let me increase the Minimax search
depth from 3 to 5, and I found that it played noticeably stronger. This is a
personal observation, not a controlled benchmark or a guarantee of stronger
play in every position.

### LLM experiment

I expected the LLM-based agent to struggle against other algorithms and human
players, but thought it would be an interesting experiment.

#### Play observations

- With `reasoning_effort="low"`, it played better than expected in my own games
  against it.
- It played some good moves, but also made obvious, disastrous mistakes that
  weakened its overall play.
- Move responses became noticeably faster after adding JSON structured output.
  This was an observation, not a measured latency comparison.

#### Implementation changes

- **Thinking depth:** made `reasoning_effort` configurable. Tried `none`, but the
  results were terrible, so switched back to `low`.
- **Maximum tokens / empty responses:** increased the completion limit from
  1,000 to 5,000 tokens. Thinking tokens share this budget with the move response.
  Added finish reason and token usage to empty-response errors so we can identify
  token exhaustion rather than assume it.
- **Timeouts:** increased the SDK timeout from 30 seconds, through 45 seconds,
  to 120 seconds, with one automatic retry.
- **Illegal moves:** the model sometimes returned moves outside the supplied
  legal-move list, such as `c8d7`. Added strict JSON structured output with the
  current legal moves as the allowed values. Local validation still rejects
  malformed or illegal responses. JSON structured output also noticeably sped up
  move responses during personal play.

These are informal observations from personal play, not a controlled comparison
of playing strength.
