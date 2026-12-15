"""An agent that plays mcts strategy."""

from typing import TYPE_CHECKING
from math import sqrt, log, inf
import random

from chesslab.agents.base import Player

if TYPE_CHECKING:
    from chess import Board, Move


EXPLORATION_PARAM = 2


class Node():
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
        if not isinstance(s_parent, int):
            raise TypeError(f"{s_parent} not type int")
        
        self.s_name: int = s_name
        self.state = state
        self.s_parent: int = s_parent
        self.s_children: list[int] = []
        self.total_score: float = 0.0
        self.num_vists: int = 0
        
        # assign if leaf and legal moves
        self.is_leaf: bool = True
        self.legal_moves: list[Move] = list(self.state.legal_moves)
    
    def expand_children(self, list_children: list[int]):
        """
        Add legal moves to children and set isleaf to False.
        Legal move ids set at tree level first then updated using
            this method.
        """
        if not len(self.legal_moves) == len(list_children):
            raise ValueError("Number legal moves must match number of children")
        
        self.s_children = list_children
        self.is_leaf = False if len(self.s_children)>0 else True

  
class MCTS():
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
        self.tree: dict = {}
        
        # set up init node and tree
        init_node: Node = Node(
            s_name=self.s_num_counter,
            state=init_state,
            s_parent=None
        )
        self._append_node_tree(node = init_node)  # add init tree state
        
    def _append_node_tree(self, node: Node):
        """Append node to tree.
        Add to s_num_counter to keep track of latest ID"""
        self.tree[self.s_num_counter] = node
        self.s_num += 1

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
        return value/num_visits+1e-10 + self.exploration_parameter*sqrt(
            log(parent_vists)/num_visits
        )
            
    def selection(self) -> None:
        """Candidate node is the node we evaluate for selection.
        s_name is its ID.
        """
        # get candidate node from tree
        S_NAME: int = 0  # get base state as we always select from here
        candidate_node: Node | None = self.tree.get(S_NAME, None)
        if candidate_node is None:
            raise ValueError(f"Node {S_NAME} does not exist in tree")
    
        # while no leaf node exists
        # choose child which max UCB1
        while not candidate_node.isleaf:
            candidate_visits: int = candidate_node.num_visits
            best_child_score: float = -inf
            best_child_name: str | None = None
            
            # iterate over children
            for c_name in candidate_node.s_children:
                child_node: Node | None = self.tree.get(c_name, None)
                if child_node is None:
                    raise ValueError(f"Node {c_name} does not exist in tree")
                        
                score: float = self._ucb1(
                    value=child_node.total_score,
                    parent_vists=candidate_visits,
                    num_visits=child_node.num_visits,
                )
                
                if score >= best_child_score:
                    best_child_score = score
                    best_child_name = c_name

            # select new candidate_node
            candidate_node = self.tree.get(best_child_name, None)
            if candidate_node is None:
                raise ValueError(f"Node {best_child_name} does not exist in tree")
        
        # if candidate node is leaf node, select
        return candidate_node.s_name
        
    def rollout(self) -> None:
        pass
    
        ## no - rollout
        
        ## yes - expand
        # for each action from current, add new state to tree
        # make not leaf
        # current = first child node
        # roll out
        
        # backprop
        
        
        
        # candidate_num_vists: int = candidate_node.num_vists
        # candidate_state: Board = candidate_node.state.copy()
        # for move in candidate_node.legal_moves:
        #     candidate_state.push(move)
            
        #     # EXPANSION
        #     # define child
        #     child_name: int = self.s_num_counter
        #     child_node: Node = Node(
        #         s_name=child_name,
        #         state=candidate_state,
        #         s_parent=s_name
        #     )
        #     self._s_num_sum()  # sum number to counter
            
        #     # add to tree
        #     self.tree[child_name] = child_node
        #     candidate_node.append_child(child_name)
            
        #     candidate_state.pop()
            
            # child_node = 
        
        
    def explansion(self) -> None:
        # define Node here which creates child nodes and add to tree
        # add to tree
        pass
    
    def backpropagation(self) -> None:  
        pass
    