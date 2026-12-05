#include <stdio.h>
#include <stdlib.h>
#include <math.h>

#define NB_QUEENS 8
#define EMPTY -1
#define INF 999999
#define MAX_LENGTH 100

typedef struct {
    int data[NB_QUEENS];
    int size;
} ListVar;

void initListVar(ListVar *list) {
    list->size = 0;
}

void appendListVar(ListVar *list, int var) {
    list->data[list->size++] = var;
}

typedef struct {
    int data[NB_QUEENS][NB_QUEENS];
    int n;
} Constraints;

void initConstraints(Constraints *c) {
    int i, j;
    for (i = 0; i < NB_QUEENS; i++) {
        for (j = 0; j < NB_QUEENS; j++) {
            c->data[i][j] = 0;
        }
    }
    c->n = NB_QUEENS;
}

int addConstraint(Constraints *c, int source, int target) {
    if (c->data[source][target] == 0) {
        c->data[source][target] = 1;
        c->data[target][source] = 1;
        return 1;
    }
    return 0;
}

ListVar getConstrains(Constraints c, int var) {
    int i;
    ListVar result;
    initListVar(&result);
    for (i = 0; i < c.n; i++) {
        if (c.data[var][i] == 1) {
            appendListVar(&result, i);
        }
    }
    return result;
}

typedef struct {
    int data[MAX_LENGTH];
    int size;
} List;

void initList(List *list) {
    list->size = 0;
}

void appendList(List *list, int value) {
    list->data[list->size++] = value;
}

typedef struct {
    int rows[NB_QUEENS];
    Constraints constraints;
} NQueens;

void initQueens(NQueens *q) {
    int i;
    for (i = 0; i < NB_QUEENS; i++) {
        q->rows[i] = EMPTY;
    }
    initConstraints(&q->constraints);
}

void initQueensWithValues(NQueens *q, int initial[NB_QUEENS]) {
    int i;
    for (i = 0; i < NB_QUEENS; i++) {
        q->rows[i] = initial[i];
    }
    initConstraints(&q->constraints);
}

int isComplete(NQueens q) {
    int i;
    for (i = 0; i < NB_QUEENS; i++) {
        if (q.rows[i] == EMPTY) {
            return 0;
        }
    }
    return 1;
}

void buildConstraintGraph(Constraints *c) {
    int i, j;
    for (i = 0; i < NB_QUEENS; i++) {
        for (j = 0; j < NB_QUEENS; j++) {
            if (i != j) {
                addConstraint(c, i, j);
            }
        }
    }
}

List getAvailable(int col, NQueens q) {
    int available[NB_QUEENS];
    int r;
    for (r = 0; r < NB_QUEENS; r++) {
        available[r] = 1;
    }

    ListVar relatedVars = getConstrains(q.constraints, col);

    for (int i = 0; i < relatedVars.size; i++) {
        int otherCol = relatedVars.data[i];
        int otherRow = q.rows[otherCol];

        if (otherRow != EMPTY) {
            for (r = 0; r < NB_QUEENS; r++) {
                if (available[r]) {
                    if (r == otherRow) {
                        available[r] = 0;
                    } else if (abs(r - otherRow) == abs(col - otherCol)) {
                        available[r] = 0;
                    }
                }
            }
        }
    }

    List result;
    initList(&result);
    for (r = 0; r < NB_QUEENS; r++) {
        if (available[r]) {
            appendList(&result, r);
        }
    }
    return result;
}

int getBestVar(NQueens q) {
    int min = INF;
    int bestCol = -1;
    int col;

    for (col = 0; col < NB_QUEENS; col++) {
        if (q.rows[col] == EMPTY) {
            int size = getAvailable(col, q).size;
            if (size < min) {
                min = size;
                bestCol = col;
            }
        }
    }
    return bestCol;
}

int explored = 0;

int backtracking(NQueens *q) {
    if (isComplete(*q)) {
        return 1;
    }

    int col = getBestVar(*q);
    if (col == -1) {
        return 0;
    }

    List available = getAvailable(col, *q);
    if (available.size == 0) {
        return 0;
    }

    int i;
    for (i = 0; i < available.size; i++) {
        int row = available.data[i];
        q->rows[col] = row;
        explored++;

        if (backtracking(q)) {
            return 1;
        }

        q->rows[col] = EMPTY;
    }

    return 0;
}

void printBoard(NQueens q) {
    int r, c;
    printf("\n=== Ban co 8 Quan Hau (8-Queens) ===\n\n");
    printf("    a   b   c   d   e   f   g   h  \n");
    printf("  +---+---+---+---+---+---+---+---+\n");

    for (r = NB_QUEENS - 1; r >= 0; r--) {
        printf("%d |", r + 1);
        for (c = 0; c < NB_QUEENS; c++) {
            if (q.rows[c] == r) {
                printf(" Q |");
            } else {
                printf("   |");
            }
        }
        printf(" %d\n", r + 1);
        printf("  +---+---+---+---+---+---+---+---+\n");
    }
    printf("    a   b   c   d   e   f   g   h  \n\n");

    printf("Toa do cac quan hau:\n");
    for (c = 0; c < NB_QUEENS; c++) {
        char colChar = 'a' + c;
        int rowNum = q.rows[c] + 1;
        printf("  - Cot %c: Hang %d (%c%d)\n", colChar, rowNum, colChar, rowNum);
    }
    printf("\n");
}

NQueens solve(NQueens q) {
    buildConstraintGraph(&q.constraints);

    explored = 0;

    if (backtracking(&q)) {
        printf("Solved\n");
    } else {
        printf("Can not solve\n");
    }
    printf("Explored %d states\n", explored);
    return q;
}

int main() {
    NQueens queens;
    initQueens(&queens);

    NQueens result = solve(queens);
    printBoard(result);

    return 0;
}
