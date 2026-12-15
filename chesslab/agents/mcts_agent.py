"""An agent that plays mcts strategy."""

import random
from math import inf, log, sqrt
from typing import TYPE_CHECKING

from chess import Board

if TYPE_CHECKING:
    from chess import Color, Move


EXPLORATION_PARAM = 2


class Node:
    def __init__(
        self,
        s_name: int,
        state: Board,
        s_parent: int | None,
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

        self.s_name: int = s_name
        self.state: Board = state
        self.s_parent: int | None = s_parent
        self.s_colour: Color = self.state.turn
        self.s_children: list[int] = []
        self.total_score: float = 0.0
        self.num_vists: int = 0

        # assign if leaf and legal moves
        # assume leaf node
        self.is_leaf: bool = True
        self.legal_moves: list[Move] = list(self.state.legal_moves)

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
    ) -> None:
        if not isinstance(time_s, int):
            raise TypeError(f"{time_s} not type int")
        if not isinstance(init_state, Board):
            raise TypeError(f"{init_state} not type Board")

        self.s_num_counter: int = 0
        self.time_s: int = time_s
        self.exploration_parameter: int = EXPLORATION_PARAM
        self.tree: dict[int, Node] = {}

        # set up init node and tree
        init_node: Node = Node(
            s_name=self.s_num_counter,
            state=init_state,
            s_parent=None,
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

        UCB1:=
            Average value (value/num_vists) +
            exploration_parameter * sqrt((ln(total_vists)/n_i)
        """
        if num_visits == 0:
            return inf

        return value / num_visits + self.exploration_parameter * sqrt(
            log(parent_vists) / num_visits
        )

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

                score: float = self._ucb1(
                    value=child_node.total_score,
                    parent_vists=candidate_visits,
                    num_visits=child_node.num_vists,
                )

                if score >= best_child_score:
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
        init_node: Node | None = self.tree.get(s_name, None)
        if not init_node:
            raise ValueError(f"Node {s_name} does not exist in tree")

        init_state: Board = init_node.state.copy()

        while not init_state.is_game_over():
            move = random.choice(list(init_state.legal_moves))
            init_state.push(move)

        return init_state

    def explansion(self, s_name: int) -> None:
        """
        Expand tree with child nodes and add as
            attribute to Node
        """
        init_node: Node | None = self.tree.get(s_name, None)
        if not init_node:
            raise ValueError(f"Node {s_name} does not exist in tree")

        init_s_name: int = init_node.s_name
        for legal_move in init_node.legal_moves.copy():
            child_state = init_node.state.copy()
            child_state.push(legal_move)

            # add child node to parent attributes
            init_node._append_children(child=self.s_num_counter)

            # define child Node
            child_node: Node = Node(
                s_name=self.s_num_counter,
                state=child_state,
                s_parent=init_s_name,
            )
            # append to tree and increase s_num_counter
            self._append_node_tree(node=child_node)

    def backpropagation(self) -> None:
        # pass node or s_name and then fix colour perspective
        # reward: simple lose, win, draw
        # points: -1, 1, 0
        pass
