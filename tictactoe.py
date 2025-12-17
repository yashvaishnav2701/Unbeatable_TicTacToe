import sys 
import pygame
import numpy as np
import random
import copy

WIDTH=600
Height = 600
ROWS=3
COLS=3
SQ_SIZE= WIDTH//COLS
LINE_WIDTH = 15
CIR_WIDTH = 15
CROSS_WIDTH = 20
RADIUS = SQ_SIZE // 4
OFFSET = 50

BG_COLOR = (28, 170, 156)
LINE_COLOR = (23, 145, 135)
CIR_COLOR = (239, 231, 200)
CROSS_COLOR = (66, 66, 66)


PLAYER_1 = 1  # Human (Cross)
PLAYER_2 = 2  # AI (Circle)

class Board:
    def __init__(self):
        self.squares=np.zeros((ROWS,COLS))
        
        self.marked_sqrs=0

    def final_state(self):
        ## return 0 - no win
        ## return 1 - p1 wins
        ## return 2 - p2 wins

        for col in range (COLS):
            if self.squares[0][col]== self.squares[1][col]==self.squares[2][col]!=0:
                return self.squares[0][col]
        
        for row in range(ROWS):
            if self.squares[row][0] == self.squares[row][1] == self.squares[row][2] != 0:
                return self.squares[row][0]
            
        if self.squares[0][0]==self.squares[1][1]==self.squares[2][2]!=0:
            return self.squares[1][1]

        if self.squares[2][0] == self.squares[1][1] == self.squares[0][2] != 0:
            return self.squares[1][1]
        
        return 0

    def mark_sqr(self,row,col,player):
        self.squares[row][col]=player
        self.marked_sqrs+=1

    def empty_sqr(self,row,col):
        return self.squares[row][col]==0
    
    def get_empty_sqrs(self):
        empty_sqrs=[]
        for row in range(ROWS):
            for col in range(COLS):
                if self.empty_sqr(row,col):
                    empty_sqrs.append((row,col))
        return empty_sqrs
    
    def is_full(self):
        return self.marked_sqrs==9
    
    def is_empty(self):
        return self.marked_sqrs==0
    
class AI:
    def __init__(self,level=1,player=2):
        self.level=level
        self.player=player

    def minimax(self,board,maximizing,alpha=-100,beta=100):

        case=board.final_state()

        if case==1:
            return 1, None
        if case==2:
            return -1, None
        
        elif board.is_full():
            return 0, None
        
        if maximizing:
            max_eval=-100
            best_move=None
            empty_sqrs=board.get_empty_sqrs()

            for (row,col) in empty_sqrs:
                temp_board=copy.deepcopy(board)
                temp_board.mark_sqr(row,col,1)

                eval=self.minimax(temp_board,False,alpha,beta)[0]

                if eval > max_eval:
                    max_eval=eval
                    best_move=(row,col)

                alpha=max(alpha,eval)
                if beta<=alpha:
                    break

            return max_eval,best_move


        elif not maximizing:
            min_eval=100
            best_move = None
            empty_sqrs = board.get_empty_sqrs()

            for (row, col) in empty_sqrs:
                temp_board = copy.deepcopy(board)
                temp_board.mark_sqr(row, col, 2)
                
               
                eval = self.minimax(temp_board, True, alpha, beta)[0] 
                
                if eval < min_eval:
                    min_eval = eval
                    best_move = (row, col)
                
                
                beta = min(beta, eval)     
                if beta <= alpha:          
                    break                 

            return min_eval, best_move
        
    def eval(self,main_board):
        if self.level==0:
            eval="random"
            move=self.rnd(main_board)

        else:
            start_maximizing= True if self.player==1 else False
            eval,move=self.minimax(main_board,start_maximizing,-100,100)

        print(f' AI has chosen move: {move} with eval: {eval}')
        return move
    
    def rnd(self,board):
        empty_sqrs=board.get_empty_sqrs()
        idx= random.randrange(0,len(empty_sqrs))
        return empty_sqrs[idx]
    
class Game:
    def __init__(self):
        self.board=Board()
        ai_choice=random.choice([1,2])
        self.ai= AI(level=1,player=ai_choice)
        self.player=1
        self.gamemode="ai"
        self.running=True
        self.show_lines()

    def show_lines(self):
        screen.fill(BG_COLOR)

        pygame.draw.line(screen, LINE_COLOR, (SQ_SIZE,0), (SQ_SIZE,Height),LINE_WIDTH)
        pygame.draw.line(screen, LINE_COLOR, (WIDTH - SQ_SIZE, 0), (WIDTH - SQ_SIZE, Height), LINE_WIDTH)

        pygame.draw.line(screen, LINE_COLOR, (0, SQ_SIZE), (WIDTH, SQ_SIZE), LINE_WIDTH)
        pygame.draw.line(screen, LINE_COLOR, (0, Height - SQ_SIZE), (WIDTH, Height - SQ_SIZE), LINE_WIDTH)
        

    def draw_fig(self,row,col):
        if self.player==1:
            start_desc = (col * SQ_SIZE + OFFSET, row * SQ_SIZE + OFFSET)
            end_desc = (col * SQ_SIZE + SQ_SIZE - OFFSET, row * SQ_SIZE + SQ_SIZE - OFFSET)
            pygame.draw.line(screen, CROSS_COLOR, start_desc, end_desc, CROSS_WIDTH)

            start_asc = (col * SQ_SIZE + OFFSET, row * SQ_SIZE + SQ_SIZE - OFFSET)
            end_asc = (col * SQ_SIZE + SQ_SIZE - OFFSET, row * SQ_SIZE + OFFSET)
            pygame.draw.line(screen, CROSS_COLOR, start_asc, end_asc, CROSS_WIDTH)

        elif self.player==2:
            center = (col * SQ_SIZE + SQ_SIZE // 2, row * SQ_SIZE + SQ_SIZE // 2)
            pygame.draw.circle(screen, CIR_COLOR, center, RADIUS, CIR_WIDTH)
        
    def make_move(self,row,col):
        self.board.mark_sqr(row,col,self.player)
        self.draw_fig(row,col)
        self.next_turn()

    def next_turn(self):
        self.player=self.player%2 +1
    
    def change_gamemode(self):
        self.gamemode= "ai" if self.gamemode=="pvp" else "pvp"
    
    def is_over(self):
        return self.board.final_state()!=0 or self.board.is_full()
    
    def reset(self):
        self.__init__()

pygame.init()
screen= pygame.display.set_mode((WIDTH,Height))
pygame.display.set_caption("TIC TAC TOE AI")
screen.fill(BG_COLOR)

def main():
    game=Game()
    board=game.board
    ai=game.ai

    while True:
        for event in pygame.event.get():
            if event.type==pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type==pygame.KEYDOWN:
                ## PRESS 'G' to change gamemode
                if event.key==pygame.K_g:
                    game.change_gamemode()
                ## PRESS 'R" to restart
                if event.key==pygame.K_r:
                    game.reset()
                    board=game.board
                    ai=game.ai
            
            if event.type==pygame.MOUSEBUTTONDOWN:
                pos=event.pos
                row=pos[1]//SQ_SIZE
                col=pos[0]//SQ_SIZE

                if board.empty_sqr(row, col) and game.running and game.player!=ai.player:
                    game.make_move(row, col)

                    if game.is_over():
                        game.running = False
            
        if game.gamemode=="ai" and game.player==ai.player and game.running:
            pygame.display.update()

            row,col=ai.eval(board)
            game.make_move(row,col)

            if game.is_over():
                game.running=False
        pygame.display.update()

if __name__=="__main__":
    main()