"""An agent that plays mcts strategy."""

import random
import time
from functools import cached_property
from math import inf, log, sqrt
from typing import TYPE_CHECKING

from chess import Board, Move

from chesslab.agents.base import Player
from chesslab.common.agentconfig import MctsConfig
from chesslab.common.scoring import score_mcts

if TYPE_CHECKING:
    from chess import Color, Outcome


class MctsAgent(Player):
    """Plays MCTS strategy for chess."""

    name = "MCTS"

    def __init__(self, agent_config: MctsConfig | None = None) -> None:
        if agent_config is None:
            agent_config = MctsConfig()
        if not isinstance(agent_config, MctsConfig):
            raise TypeError("agent_config must be a MctsConfig")

        self.time_s: int = agent_config.time_s
        self.max_rollout: int = agent_config.max_rollout
        self.exploration_parameter: float = agent_config.exploration_parameter
        self.decisive_moves: bool = agent_config.decisive_moves
        self.rng = random.Random(agent_config.seed)

    def choose_move(self, board: Board) -> Move:
        mcts: MCTS = MCTS(
            init_state=board,
            time_s=self.time_s,
            max_rollout=self.max_rollout,
            exploration_parameter=self.exploration_parameter,
            rng=self.rng,
            decisive_moves=self.decisive_moves,
        )
        move: Move | None = mcts.choose_move()
        return move


class Node:
    def __init__(
        self,
        s_name: int,
        state: Board,
        s_parent: int | None,
        p_action: Move | None,
    ) -> None:
        """Custom Node class for tree.
        a_parent is action to get to Node state.
        """
        if not isinstance(s_name, int):
            raise TypeError(f"{s_name} not type int")
        if not isinstance(state, Board):
            raise TypeError(f"{state} not type Board")
        if s_parent is not None and not isinstance(s_parent, int):
            raise TypeError(f"{s_parent} not type int")
        if s_parent is not None and not isinstance(p_action, Move):
            raise TypeError(f"{p_action} not type Move")

        self.s_name: int = s_name
        self.state: Board = state
        self.s_parent: int | None = s_parent

        # action parent took to get to this state
        self.p_action: Move | None = p_action
        self.s_colour: Color = self.state.turn
        self.total_score: float = 0.0
        self.num_vists: int = 0

        self.is_leaf: bool = True
        self.s_children: list[int] = []  # for tree

    # creates property first time its called
    @cached_property
    def legal_moves(self) -> list[Move]:
        return list(self.state.legal_moves)

    def _append_children(self, child: int):
        """
        Add legal moves to children and set isleaf to False.
        Legal move ids set at tree level first then updated using
            this method.

        Mutable so once accessed it updates the same object.
        """
        self.s_children.append(child)
        self.is_leaf = False if len(self.s_children) > 0 else True


class MCTS:
    def __init__(
        self,
        init_state: Board,
        time_s: int,
        max_rollout: int,
        exploration_parameter: float,
        rng: random.Random | None = None,
        *,
        decisive_moves: bool = True,
    ) -> None:
        if not isinstance(time_s, int):
            raise TypeError(f"{time_s} not type int")
        if not isinstance(init_state, Board):
            raise TypeError(f"{init_state} not type Board")

        self.s_num_counter: int = 0
        self.time_s: int = time_s
        self.max_rollout: int = max_rollout
        self.exploration_parameter: float = exploration_parameter
        self.decisive_moves: bool = decisive_moves
        self.rng = rng if rng is not None else random.Random(MctsConfig().seed)
        self.tree: dict[int, Node] = {}
        self.colour: Color = init_state.turn  # get init state colour

        # set up init node and tree
        init_node: Node = Node(
            s_name=self.s_num_counter,
            state=init_state,
            s_parent=None,
            p_action=None,
        )
        self._append_node_tree(node=init_node)  # add init tree state

    def _append_node_tree(self, node: Node):
        """Append node to tree.
        Add to s_num_counter to keep track of latest ID"""
        self.tree[self.s_num_counter] = node
        self.s_num_counter += 1

    def _ucb1(
        self,
        value: float,
        log_parent_visits: float,
        num_visits: int,
    ) -> float:
        """ucb1 algorithm for exploration/exploitaion

        Adversial ucb1 for selection only. Flips direction of score to
            represent more realistic moves each player would make.
        Zero sum game so black may want to max while white min the score.
        Selection only. Backprop is from root players perspective and
            tries to max their score.

        UCB1:=
            Average value (value/num_vists) +
            exploration_parameter * sqrt((ln(total_vists)/n_i)
        """
        if num_visits == 0:
            return inf

        return value / num_visits + self.exploration_parameter * sqrt(
            log_parent_visits / num_visits
        )

    @staticmethod
    def _find_mate_in_one(board: Board) -> Move | None:
        for move in board.legal_moves:
            board.push(move)
            try:
                if board.is_checkmate():
                    return move
            finally:
                board.pop()
        return None

    def _select_final_move(self) -> Move:
        """Rank root moves by visits and average score."""
        S_NAME: int = 0  # get base state as we always select from here
        candidate_node: Node | None = self.tree.get(S_NAME, None)
        if not candidate_node:
            raise ValueError(f"Node {S_NAME} does not exist in tree")

        best_vists: float = -inf
        best_score: float = -inf
        best_move = self.rng.choice(candidate_node.legal_moves)
        for c_name in candidate_node.s_children:
            child_node: Node | None = self.tree.get(c_name, None)
            if not child_node:
                raise ValueError(f"Node {c_name} does not exist in tree")

            move = child_node.p_action
            if move is None:
                raise ValueError(f"Child node {c_name} has no move")
            visits = child_node.num_vists
            if visits == 0:
                continue

            if visits > best_vists:
                best_vists = visits
                best_score = child_node.total_score / visits
                best_move = move
            elif visits == best_vists and child_node.total_score / visits > best_score:
                best_score = child_node.total_score / visits
                best_move = move
        return best_move

    def choose_move(self) -> Move:
        if self.decisive_moves:
            mate = self._find_mate_in_one(self.tree[0].state)
            if mate is not None:
                return mate

        start: float = time.time()
        colour: Color = self.colour

        while time.time() - start <= self.time_s:
            # load node and check
            selected_node: Node = self.selection()

            # check if node has an outcome (terminated)
            # avoid rolling out or expanding
            s_final: Board = selected_node.state
            outcome: Outcome | None = s_final.outcome()
            if outcome is not None:
                score: float = score_mcts(s_final, colour, outcome=outcome)
                self.backpropagation(selected_node, score)
                continue

            # roll out or expand
            if selected_node.num_vists == 0:
                score: float = self.rollout(selected_node, outcome=outcome)
            else:
                # selected node becomes new child node
                selected_node: Node = self.expansion(selected_node)
                score: float = self.rollout(
                    selected_node,
                    outcome=selected_node.state.outcome(),
                )

            self.backpropagation(selected_node, score)

        return self._select_final_move()

    def selection(self) -> Node:
        """Candidate node is the node we evaluate for selection.
        s_name is its ID.
        """
        # get candidate node from tree
        # get base state as we always select from here
        candidate_node: Node | None = self.tree.get(0, None)
        if not candidate_node:
            raise ValueError(f"Node {0} does not exist in tree")

        # while no leaf node exists
        # choose child which max UCB1
        while not candidate_node.is_leaf:
            log_candidate_visits: float = log(candidate_node.num_vists)
            best_child_score: float = -inf
            best_child_name: int | None = None

            # calculate once per candidate
            # adversial UCB - flipping values
            # read _ucb1 docstring
            root_colour: Color = self.colour
            same_player: bool = candidate_node.s_colour == root_colour

            # iterate over children
            for c_name in candidate_node.s_children:
                child_node: Node | None = self.tree.get(c_name, None)
                if not child_node:
                    raise ValueError(f"Node {c_name} does not exist in tree")

                value = child_node.total_score
                if not same_player:
                    value = -value

                score: float = self._ucb1(
                    value=value,
                    log_parent_visits=log_candidate_visits,
                    num_visits=child_node.num_vists,
                )

                if score > best_child_score:
                    best_child_score = score
                    best_child_name = c_name

            # select new candidate_node
            if best_child_name is None:
                raise ValueError("No child node was selected")

            candidate_node = self.tree.get(best_child_name, None)
            if not candidate_node:
                raise ValueError(f"Node {best_child_name} does not exist in tree")

        # if candidate node is leaf node, select
        return candidate_node

    def rollout(
        self,
        selected_node: Node,
        *,
        outcome: Outcome | None,
    ) -> float:
        """Roll out and score, reusing the supplied starting position's outcome."""
        # don't modify state associated with node
        board: Board = selected_node.state
        game_state: Board = board.copy(
            stack=min(board.halfmove_clock, len(board.move_stack))
        )

        ply_count: int = 0
        while outcome is None and ply_count < self.max_rollout:
            move = self.rng.choice(list(game_state.legal_moves))
            game_state.push(move)
            ply_count += 1
            outcome = game_state.outcome()

        return score_mcts(
            game_state,
            self.colour,
            outcome=outcome,
        )

    def expansion(self, selected_node: Node) -> Node:
        """
        Expand tree with child nodes and add as
            attribute to Node
        """
        if not selected_node.legal_moves:
            raise ValueError("Cannot expand a node with no legal moves")

        s_name: int = selected_node.s_name
        for legal_move in selected_node.legal_moves:
            board: Board = selected_node.state
            child_state: Board = board.copy(
                stack=min(board.halfmove_clock, len(board.move_stack))
            )
            child_state.push(legal_move)

            # add child node to parent attributes
            selected_node._append_children(child=self.s_num_counter)

            # define child Node
            child_node: Node = Node(
                s_name=self.s_num_counter,
                state=child_state,
                s_parent=s_name,
                p_action=legal_move,
            )
            # append to tree and increase s_num_counter
            self._append_node_tree(node=child_node)

        # return last child node to start with
        # could be random or first
        return self.tree[selected_node.s_children[0]]

    def backpropagation(self, backprop_node: Node, final_score: float) -> None:
        """Backpropagate normalized root-player scores and visits from s_name."""

        # backprop from node (expanded/selected node)
        while True:
            backprop_node.total_score += final_score
            backprop_node.num_vists += 1

            s_parent = backprop_node.s_parent
            if s_parent is None:
                break

            parent_node = self.tree.get(s_parent)
            if parent_node is None:
                raise ValueError(f"Node {s_parent} does not exist in tree")

            backprop_node = parent_node
