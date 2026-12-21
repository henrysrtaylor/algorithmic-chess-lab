# Results

## General results

Compared with the Connect 4 experiments in the
[previous work on Minimax, Q-Learning and MCTS](https://arxiv.org/abs/2405.16595),
chess is a much more complicated domain, with a larger and more varied set of
possible moves. The larger search space makes it harder to search deeply or run
enough simulations within the same local compute budget.

Some algorithms therefore appear weaker in chess than their Connect 4 versions
under comparable local resource constraints. Efficiency improvements to search,
board evaluation, and simulation are needed to make better use of that compute.

## Minimax move-ordering observation

In informal real-game play, move ordering let me increase the Minimax search
depth from 3 to 5, and I found that it played noticeably stronger. This is a
personal observation, not a controlled benchmark or a guarantee of stronger
play in every position.

## LLM experiment

I expected the LLM-based agent to struggle against other algorithms and human
players, but thought it would be an interesting experiment.

### Observations

- With `reasoning_effort="low"`, it played better than expected in my own games
  against it.
- It played some good moves, but also made obvious, disastrous mistakes that
  weakened its overall play.
- Move responses became noticeably faster after adding JSON structured output.
  This was an observation, not a measured latency comparison.

### Problems and changes made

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
