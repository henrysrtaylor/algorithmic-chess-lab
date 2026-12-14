"""An agent that plays mcts strategy."""

import random

import chess

from chesslab.agents.base import Player


EXPLORATION_PARAM = 2


class Node():
    def __init__(
        self,
        s_name: int,
        # state:,
        s_parent: int | None,
    ) -> None:
        """a_parent is action to get to Node state"""
        self.s_name: int = s_name
        # self.state = state
        self.total_score: int = 0
        self.num_vists: int = 0
        self.s_parent: int | None = s_parent
        self.a_parent: str | None = None
        self.s_children: list | None = None
             
        
class MCTS():
    def __init__(
        self,
        # state: 
        time_s: int,
    ) -> None:
        self.s_num: int = 0
        self.time_s: int = time_s
        self.exploration_parameter: int = EXPLORATION_PARAM
    
        # set up init node and tree
        init_node = Node(s_name=self.s_num, s_parent=None)
        self.tree = {self.s_num: init_node}
                
    def _ucb1(self) -> int | None:
        """ucb1 algorithm for exploration/exploitaion
        
        UCB1:=
            Average value (total/num_vists) +
            exploration_parameter * sqrt((ln(total_vists)/n_i)
        """
        pass
    
    def selection(self) -> None:
        pass
    
    def rollout(self) -> None:
        pass
    
    def explansion(self) -> None:
        # define Node
        pass
    
    def backpropagation(self) -> None:  
        pass
    