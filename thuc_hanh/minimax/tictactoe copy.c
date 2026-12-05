#include <stdio.h>
#include <stdlib.h>
#include <limits.h>

#define EMPTY ' '
#define HUMAN 'X'
#define AI 'O'

#define BOARD_SIZE 5
#define BOARD_CELLS (BOARD_SIZE * BOARD_SIZE)
#define WINNING_LINE_COUNT 12
#define MAX_DEPTH 4
#define WIN_SCORE 100000

char board[25];

/* 5 hang, 5 cot va 2 duong cheo. Can du 5 quan de thang. */
const int winning_lines[WINNING_LINE_COUNT][BOARD_SIZE] = {
    {0, 1, 2, 3, 4},
    {5, 6, 7, 8, 9},
    {10, 11, 12, 13, 14},
    {15, 16, 17, 18, 19},
    {20, 21, 22, 23, 24},
    {0, 5, 10, 15, 20},
    {1, 6, 11, 16, 21},
    {2, 7, 12, 17, 22},
    {3, 8, 13, 18, 23},
    {4, 9, 14, 19, 24},
    {0, 6, 12, 18, 24},
    {4, 8, 12, 16, 20}
};

void init_board() { 
    int i; 
    for (i = 0; i < BOARD_CELLS; i++) { 
        board[i] = EMPTY; 
    } 
} 


void display_board() {
    int i;

    printf("\n");

    for (i = 0; i < BOARD_CELLS; i++) {
        if (board[i] == EMPTY) {
            printf(" %2d ", i + 1);
        } else {
            printf(" %2c ", board[i]);
        }

        if (i % BOARD_SIZE != BOARD_SIZE - 1) {
            printf("|");
        } else if (i != BOARD_CELLS - 1) {
            printf("\n----+----+----+----+----\n");
        }
    }

    printf("\n\n");
}

char check_winner(void) {
    for (int i = 0; i < WINNING_LINE_COUNT; i++) {
        char first = board[winning_lines[i][0]];
        if (first == EMPTY) continue;

        int j;
        for (j = 1; j < BOARD_SIZE; j++) {
            if (board[winning_lines[i][j]] != first) break;
        }
        if (j == BOARD_SIZE) return first;
    }
    return EMPTY;
}

int is_full() { 
    int i; 
    for (i = 0; i < BOARD_CELLS; i++) { 
        if (board[i] == EMPTY) { 
            return 0; 
        } 
    } 
    return 1; 
} 
 
/* Kiem tra trang thai ket thuc */ 
int is_terminal() { 
    return check_winner() != EMPTY || is_full(); 
} 

/* Diem uoc luong khi dat gioi han do sau: uu tien duong chua bi chan. */
int evaluate(int depth) {
    char winner = check_winner();
    if (winner == AI) return WIN_SCORE - depth;
    if (winner == HUMAN) return depth - WIN_SCORE;
    if (is_full()) return 0;

    const int weights[5] = {0, 1, 10, 100, 1000};
    int score = 0;
    for (int i = 0; i < WINNING_LINE_COUNT; i++) {
        int ai_count = 0;
        int human_count = 0;
        for (int j = 0; j < BOARD_SIZE; j++) {
            char cell = board[winning_lines[i][j]];
            if (cell == AI) ai_count++;
            else if (cell == HUMAN) human_count++;
        }
        if (human_count == 0) score += weights[ai_count];
        if (ai_count == 0) score -= weights[human_count];
    }
    return score;
}

int is_valid_move(int move) { 
    return move >= 0 && move < BOARD_CELLS && board[move] == EMPTY; 
}

/* Cau truc luu ket qua tim kiem */ 
typedef struct { 
    int score; 
    int move; 
    long long nodes; 
} SearchResult; 

SearchResult minimax(int depth, int maximizing){
    SearchResult result;
    int move;
    int score;
    SearchResult child;
    result.nodes = 1;
    result.move = -1;

    if(is_terminal() || depth >= MAX_DEPTH){
        result.score = evaluate(depth);
        return result;
    }

    if(maximizing){
        result.score = INT_MIN;

        for(move = 0; move < BOARD_CELLS; move++){
            if(board[move] == EMPTY){
                board[move] = AI;
                child = minimax(depth+1, 0);
                board[move] = EMPTY;
                result.nodes += child.nodes;
                score = child.score;
                if(score > result.score){
                    result.score = score;
                    result.move = move;
                }
            }



        }


    }else {
        result.score = INT_MAX; 
        for (move = 0; move < BOARD_CELLS; move++) { 
            if (board[move] == EMPTY) { 
                board[move] = HUMAN; 
                child = minimax(depth + 1, 1); 
                board[move] = EMPTY; 
                result.nodes += child.nodes; 
                score = child.score; 
                if (score < result.score) { 
                    result.score = score; 
                    result.move = move; 
                } 
            } 
        } 
    }
    return result;


}


SearchResult alpha_beta(int depth, int maximizing, int alpha, int beta) {
    SearchResult result;
    SearchResult child;
    int move;
    int score;

    result.nodes = 1;
    result.move = -1;

    /* Dieu kien dung */
    if (is_terminal() || depth >= MAX_DEPTH) {
        result.score = evaluate(depth);
        return result;
    }

    if (maximizing) {
        /* Luot AI (MAX) */
        result.score = INT_MIN;

        for (move = 0; move < BOARD_CELLS; move++) {
            if (board[move] == EMPTY) {
                board[move] = AI;

                child = alpha_beta(depth + 1, 0, alpha, beta);

                board[move] = EMPTY;
                result.nodes += child.nodes;
                score = child.score;

                if (score > result.score) {
                    result.score = score;
                    result.move = move;
                }

                if (result.score > alpha) {
                    alpha = result.score;
                }

                /* Cat tia */
                if (alpha >= beta) {
                    break;
                }
            }
        }
    } else {
        /* Luot HUMAN (MIN) */
        result.score = INT_MAX;

        for (move = 0; move < BOARD_CELLS; move++) {
            if (board[move] == EMPTY) {
                board[move] = HUMAN;

                child = alpha_beta(depth + 1, 1, alpha, beta);

                board[move] = EMPTY;
                result.nodes += child.nodes;
                score = child.score;

                if (score < result.score) {
                    result.score = score;
                    result.move = move;
                }

                if (result.score < beta) {
                    beta = result.score;
                }

                /* Cat tia */
                if (alpha >= beta) {
                    break;
                }
            }
        }
    }

    return result;
}


void human_move(void) {
    int move;

    while (1) {
        printf("Nhap vi tri (1-25): ");

        int input_status = scanf("%d", &move);
        if (input_status == EOF) {
            printf("\nKet thuc nhap.\n");
            exit(0);
        }
        if (input_status != 1) {
            printf("Vui long nhap mot so nguyen!\n");

            /* Loai bo ky tu khong hop le */
            int ch;
            while ((ch = getchar()) != '\n' && ch != EOF) {
                /* Bo qua */
            }
            continue;
        }

        move--;

        if (is_valid_move(move)) {
            board[move] = HUMAN;
            break;
        }

        printf("Nuoc di khong hop le. Hay thu lai!\n");
    }
}


void ai_move(int algorithm) {
    SearchResult result_minimax;
    SearchResult result_alpha_beta;
    int move;

    /* Chay Minimax */
    result_minimax = minimax(0, 1);

    /* Chay Alpha-Beta */
    result_alpha_beta = alpha_beta(
        0, 1, INT_MIN, INT_MAX
    );

    /* So sanh hai thuat toan */
    printf("\n========== SO SANH ==========\n");

    printf("Minimax:\n");
    printf(" Diem: %d\n", result_minimax.score);
    printf(" So nut: %lld\n", result_minimax.nodes);

    printf("\nAlpha-Beta Pruning:\n");
    printf(" Diem: %d\n", result_alpha_beta.score);
    printf(" So nut: %lld\n", result_alpha_beta.nodes);

    if (result_minimax.nodes > 0) {
        double reduction =
            100.0 *
            (result_minimax.nodes - result_alpha_beta.nodes)
            / result_minimax.nodes;

        printf("\nTy le giam so nut: %.2f%%\n", reduction);
    }

    /* Chon nuoc di theo thuat toan */
    if (algorithm == 1) {
        move = result_minimax.move;
    } else {
        move = result_alpha_beta.move;
    }

    if (move >= 0) {
        board[move] = AI;
        printf("\nAI danh vao o %d.\n", move + 1);
    }
}


int main(void) {
    int algorithm;
    char winner;

    init_board();

    printf("====================================\n");
    printf(" TIC-TAC-TOE 5x5 - ADVERSARIAL SEARCH\n");
    printf("====================================\n");

    printf("1. Minimax\n");
    printf("2. Alpha-Beta Pruning\n");

    do {
        printf("Chon thuat toan (1/2): ");

        if (scanf("%d", &algorithm) != 1) {
            printf("Lua chon khong hop le!\n");
            return 1;
        }

        if (algorithm != 1 && algorithm != 2) {
            printf("Vui long chon 1 hoac 2.\n");
        }

    } while (algorithm != 1 && algorithm != 2);

    printf("\nBan la X, AI la O.\n");
    printf("Ban co 25 o, chon vi tri tu 1 den 25.\nNoi du 5 quan theo hang, cot hoac duong cheo de thang.\n");

    display_board();

    while (!is_terminal()) {

        /* Luot nguoi choi */
        human_move();
        display_board();

        if (is_terminal()) {
            break;
        }

        /* Luot AI */
        ai_move(algorithm);
        display_board();
    }

    winner = check_winner();

    printf("========== KET QUA ==========\n");

    if (winner == HUMAN) {
        printf("Ban da thang!\n");
    } else if (winner == AI) {
        printf("AI da thang!\n");
    } else {
        printf("Hoa!\n");
    }

    return 0;
}
