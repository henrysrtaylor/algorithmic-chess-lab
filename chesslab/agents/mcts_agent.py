"""An agent that plays mcts strategy."""

from typing import TYPE_CHECKING
from math import sqrt, log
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
        self.s_children: list[int | None] = []
        self.total_score: int = 0
        self.num_vists: int = 0
        
        # assign if leaf and legal moves
        self.is_leaf: bool = True or not bool(self.state.legal_moves)
        self.legal_moves: list[Move] = list(self.state.legal_moves)
        
    def append_child(self, child_id: int):
        """Append child ID as attribute"""
        if not isinstance(child_id, int):
            raise TypeError(f"Child node id: {child_id} must be int")
        self.s_children.append(child_id)

  
class MCTS():
    def __init__(
        self,
        state: Board,
        time_s: int,
    ) -> None:
        if not isinstance(time_s, int):
            raise TypeError(f"{time_s} not type int")
        if not isinstance(state, Board):
            raise TypeError(f"{state} not type Board")
        
        self.state: Board
        self.s_num_counter: int = 0
        self.time_s: int = time_s
        self.exploration_parameter: int = EXPLORATION_PARAM
    
        # set up init node and tree
        init_node: Node = Node(
            s_name=self.s_num_counter,
            state=self.state,
            s_parent=None
        )
        self.tree: dict = {self.s_num: init_node}
        self._s_num_sum()  # sum one to counter to track.
        
    def _s_num_sum(self):
        """Add to s_num to keep track of latest ID"""
        self.s_num += 1
    
    def selection(self, s_name: int) -> None:
        """Candidate it where we need to make a selection from.
        s_name is its ID.
        """
        # get candidate node from tree
        candidate_node: Node | None = self.tree.get(s_name, None)
        if candidate_node is None:
            raise ValueError(f"Node {s_name} does not exist in tree")
        
        def _ucb1(
            self,
            value: int,
            parent_vists: int,
            num_visits: int,
        ) -> float | None:
            """ucb1 algorithm for exploration/exploitaion
            
            UCB1:=
                Average value (value/num_vists) +
                exploration_parameter * sqrt((ln(total_vists)/n_i)
            """            
            return value/num_visits+1e-10 + self.exploration_parameter*sqrt(
                log(parent_vists)/num_visits
            )      
            
        
        # get candidate state
        
        ## selection
        # for each child on Tree
        # max ucb to select until leaf
        
        # is visted before?
        
        ## no - rollout
        
        ## yes - expand
        # for each action from current, add new state to tree
        # current = first child node
        # roll out
        
        # backprop
        
        candidate_num_vists: int = candidate_node.num_vists
        candidate_state: Board = candidate_node.state.copy()
        for move in candidate_node.legal_moves:
            candidate_state.push(move)
            
            # EXPANSION
            # define child
            child_name: int = self.s_num_counter
            child_node: Node = Node(
                s_name=child_name,
                state=candidate_state,
                s_parent=s_name
            )
            self._s_num_sum()  # sum number to counter
            
            # add to tree
            self.tree[child_name] = child_node
            candidate_node.append_child(child_name)
            
            candidate_state.pop()
            
            # child_node = 
        
        
                

    def rollout(self) -> None:
        pass
    
    def explansion(self) -> None:
        # define Node here which creates child nodes and add to tree
        # add to tree
        pass
    
    def backpropagation(self) -> None:  
        pass
    