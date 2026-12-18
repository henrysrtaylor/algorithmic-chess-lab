"""An agent that plays mcts strategy."""

import random
import time
from math import inf, log, sqrt
from typing import TYPE_CHECKING

from chess import Board, Move

from chesslab.agents.base import Player
from chesslab.agents.scoring import score_board

if TYPE_CHECKING:
    from chess import Color


class MctsAgent(Player):
    """Plays MCTS strategy for chess."""

    name = "MCTS"

    def __init__(
        self,
        time_s: int = 5,
        max_rollout: int = 4,
        exploration_parameter: float = 2
    ) -> None:
        self.time_s: int = time_s
        self.max_rollout: int = max_rollout
        self.exploration_parameter: float = exploration_parameter

    def choose_move(self, board: Board) -> Move:
        mcts: MCTS = MCTS(
            init_state=board,
            time_s=self.time_s,
            max_rollout=self.max_rollout,
            exploration_parameter=self.exploration_parameter,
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

        # assign if leaf and legal moves
        # assume leaf node
        self.is_leaf: bool = True
        self.s_children: list[int] = []  # for tree
        self.legal_moves: list[Move] = list(self.state.legal_moves)  # based on board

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
    ) -> None:
        if not isinstance(time_s, int):
            raise TypeError(f"{time_s} not type int")
        if not isinstance(init_state, Board):
            raise TypeError(f"{init_state} not type Board")

        self.s_num_counter: int = 0
        self.time_s: int = time_s
        self.max_rollout: int = max_rollout
        self.exploration_parameter: float = exploration_parameter
        self.tree: dict[int, Node] = {}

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
        parent_vists: int,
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
            log(parent_vists) / num_visits
        )

    def _select_final_move(self) -> Move:
        """finally select move after algorithm has ran."""
        S_NAME: int = 0  # get base state as we always select from here
        candidate_node: Node | None = self.tree.get(S_NAME, None)
        if not candidate_node:
            raise ValueError(f"Node {S_NAME} does not exist in tree")

        best_score: float = -inf
        best_move: Move | None = random.choice(candidate_node.legal_moves)
        for c_name in candidate_node.s_children:
            child_node: Node | None = self.tree.get(c_name, None)
            if not child_node:
                raise ValueError(f"Node {c_name} does not exist in tree")

            # if child node does not have vists
            # ie no data, then skip
            if child_node.num_vists == 0:
                continue
            
            c_score = child_node.total_score / child_node.num_vists
            if c_score > best_score:
                best_score = c_score
                best_move = child_node.p_action

        if best_move is None:
            return random.choice(candidate_node.legal_moves)

        return best_move

    def choose_move(self) -> Move:
        start: float = time.time()

        while time.time() - start <= self.time_s:
            # load node and check
            selected_s_name: int = self.selection()
            selected_node: Node | None = self.tree.get(selected_s_name, None)
            if not selected_node:
                raise ValueError(f"Node {selected_s_name} does not exist in tree")

            # check if node has an outcome (terminated)
            # avoid rolling out or expanding
            s_final: Board = selected_node.state
            if s_final.outcome(claim_draw=True) is not None:
                self.backpropagation(selected_s_name, s_final)
                continue

            # roll out or expand
            if selected_node.num_vists == 0:
                s_final: Board = self.rollout(selected_s_name)
            else:
                self.explansion(selected_s_name)

                # select child s_name
                selected_s_name: int = random.choice(selected_node.s_children)
                s_final: Board = self.rollout(selected_s_name)

            self.backpropagation(selected_s_name, s_final)

        return self._select_final_move()

    def selection(self) -> int:
        """Candidate node is the node we evaluate for selection.
        s_name is its ID.
        """
        # get candidate node from tree
        S_NAME: int = 0  # get base state as we always select from here
        candidate_node: Node | None = self.tree.get(S_NAME, None)
        if not candidate_node:
            raise ValueError(f"Node {S_NAME} does not exist in tree")

        # while no leaf node exists
        # choose child which max UCB1
        while not candidate_node.is_leaf:
            candidate_visits: int = candidate_node.num_vists
            best_child_score: float = -inf
            best_child_name: int | None = None

            # iterate over children
            for c_name in candidate_node.s_children:
                child_node: Node | None = self.tree.get(c_name, None)
                if not child_node:
                    raise ValueError(f"Node {c_name} does not exist in tree")

                # adversial UCB - flipping values
                # read _ucb1 docstring
                root_colour = self.tree[0].s_colour
                same_player = candidate_node.s_colour == root_colour

                value = child_node.total_score
                if not same_player:
                    value = -value

                score: float = self._ucb1(
                    value=value,
                    parent_vists=candidate_visits,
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
        return candidate_node.s_name

    def rollout(self, s_name: int) -> Board:
        """Rollout play from given s_name node."""
        selected_node: Node | None = self.tree.get(s_name, None)
        if not selected_node:
            raise ValueError(f"Node {s_name} does not exist in tree")

        # don't modify state associated with node
        game_state: Board = selected_node.state.copy()

        ply_count: int = 0
        end_rollout: bool = (
                game_state.is_game_over(claim_draw=True) or
                ply_count >= self.max_rollout
            )
        while not end_rollout:
            move = random.choice(list(game_state.legal_moves))
            game_state.push(move)
            
            ply_count+=1
            end_rollout = (
                game_state.is_game_over(claim_draw=True) or
                ply_count >= self.max_rollout
            )

        # return outcome
        return game_state

    def explansion(self, s_name: int) -> None:
        """
        Expand tree with child nodes and add as
            attribute to Node
        """
        init_node: Node | None = self.tree.get(s_name, None)
        if not init_node:
            raise ValueError(f"Node {s_name} does not exist in tree")

        for legal_move in init_node.legal_moves.copy():
            child_state = init_node.state.copy()
            child_state.push(legal_move)

            # add child node to parent attributes
            init_node._append_children(child=self.s_num_counter)

            # define child Node
            child_node: Node = Node(
                s_name=self.s_num_counter,
                state=child_state,
                s_parent=s_name,
                p_action=legal_move,
            )
            # append to tree and increase s_num_counter
            self._append_node_tree(node=child_node)

    def backpropagation(self, s_name: int, s_final: Board | None) -> None:
        """Backpropagate normalized root-player scores and visits from s_name."""

        if not s_final or not isinstance(s_final, Board):
            raise TypeError("s_final not type Board")

        # get init_node so we can tell whos turn it is
        init_node: Node | None = self.tree.get(0, None)
        if not init_node:
            raise ValueError(f"Node {0} does not exist in tree")

        # backprop node to backprop from it
        backprop_node: Node | None = self.tree.get(s_name, None)
        if not backprop_node:
            raise ValueError(f"Node {s_name} does not exist in tree")

        # score end state
        colour: Color = init_node.s_colour
        s_final_score: float = score_board(s_final, colour, normalise=True)

        # backprop from s_name (expanded/selected node)
        while True:
            backprop_node.total_score += s_final_score
            backprop_node.num_vists += 1

            s_parent = backprop_node.s_parent
            if s_parent is None:
                break

            backprop_node = self.tree.get(s_parent)
            if backprop_node is None:
                raise ValueError(f"Node {s_parent} does not exist in tree")
