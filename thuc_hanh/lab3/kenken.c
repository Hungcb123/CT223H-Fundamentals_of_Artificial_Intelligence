#include <stdio.h>
#include <stdlib.h>

#define NB_ROWS 4 
#define NB_COLUMNS 4 
#define MAX_VALUE 5 
#define EMPTY 0 
#define INF 999999 
#define MAX_LENGTH 100
#define MAX_CAGES 20

typedef struct {
    int x, y;
} Coord;

typedef struct {
    Coord data[1000];
    int size;
} ListCoord;

void initListCoord(ListCoord *list) { 
    list->size = 0; 
} 
 
void appendListCoord(ListCoord *list, Coord coord) { 
    list->data[list->size++] = coord; 
} 

typedef struct { 
    int data[NB_ROWS * NB_COLUMNS][NB_ROWS * NB_COLUMNS]; 
    int n;  
} Constraints;

void initConstraints(Constraints *c) { 
    int i, j; 
    for (i = 0; i < NB_ROWS * NB_COLUMNS; i++) {
        for (j = 0; j < NB_ROWS * NB_COLUMNS; j++) {
            c->data[i][j] = 0; 
        }
    }
    c->n = NB_ROWS * NB_COLUMNS; 
} 

int toIndex(Coord coord) { 
    return NB_COLUMNS * coord.x + coord.y; 
} 

Coord toCoord(int vertex) { 
    Coord coord; 
    coord.x = vertex / NB_COLUMNS; 
    coord.y = vertex % NB_COLUMNS; 
    return coord; 
} 

int addConstraint(Constraints *c, Coord source, Coord target) { 
    int u = toIndex(source); 
    int v = toIndex(target); 
    if (c->data[u][v] == 0) { 
        c->data[u][v] = 1; 
        c->data[v][u] = 1; 
        return 1; 
    } 
    return 0; 
} 

ListCoord getConstrains(Constraints c, Coord coord) { 
    int i; 
    int v = toIndex(coord); 
    ListCoord result; 
    initListCoord(&result); 
    for (i = 0; i < c.n; i++) {
        if (c.data[v][i] == 1) {
            appendListCoord(&result, toCoord(i)); 
        }
    }
    return result; 
} 

typedef struct {
    char op;
    int target;
    Coord cells[10];
    int numCells;
} Cage;

typedef struct { 
    int cells[NB_ROWS][NB_COLUMNS]; 
    Constraints constraints; 
    Cage cages[MAX_CAGES];
    int numCages;
    int cageMap[NB_ROWS][NB_COLUMNS];
} KenKen; 

void initKenKen(KenKen *kenken) { 
    int i, j; 
    for (i = 0; i < NB_ROWS; i++) {
        for (j = 0; j < NB_COLUMNS; j++) {
            kenken->cells[i][j] = EMPTY; 
            kenken->cageMap[i][j] = -1;
        }
    }
    kenken->numCages = 0;
    initConstraints(&kenken->constraints); 
} 

//Mục đích: thêm một nhóm ô mới vào bảng
void addCage(KenKen *kenken, char op, int target, int numCells, Coord cells[]) {
    int idx = kenken->numCages;
    kenken->cages[idx].op = op;
    kenken->cages[idx].target = target;
    kenken->cages[idx].numCells = numCells;
    for (int i = 0; i < numCells; i++) {
        kenken->cages[idx].cells[i] = cells[i];
        kenken->cageMap[cells[i].x][cells[i].y] = idx;
    }
    kenken->numCages++;
}

void printKenKen(KenKen kenken) { 
    int i, j; 
    printf("\n--- KenKen 4x4 Result ---\n"); 
    printf("+---+---+---+---+\n"); 
    for (i = 0; i < NB_ROWS; i++) { 
        printf("|"); 
        for (j = 0; j < NB_COLUMNS; j++) { 
            if (kenken.cells[i][j] == EMPTY) 
                printf("   |"); 
            else 
                printf(" %d |", kenken.cells[i][j]); 
        } 
        printf("\n+---+---+---+---+\n"); 
    } 
} 

int isComplete(KenKen kenken) { 
    int i, j; 
    for (i = 0; i < NB_ROWS; i++) {
        for (j = 0; j < NB_COLUMNS; j++) {
            if (kenken.cells[i][j] == EMPTY) {
                return 0; 
            }
        }
    }
    return 1; 
} 

void addConstraints(Coord pos, Constraints *c) { 
    int row = pos.x; 
    int col = pos.y; 
    int i; 
    
    for (i = 0; i < NB_ROWS; i++) { 
        if (i != row) { 
            Coord neighbor = {i, col}; 
            addConstraint(c, pos, neighbor); 
        } 
    } 
    
    for (i = 0; i < NB_COLUMNS; i++) { 
        if (i != col) { 
            Coord neighbor = {row, i}; 
            addConstraint(c, pos, neighbor); 
        } 
    } 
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

int isCageValidPartial(Cage cage, int cells[NB_ROWS][NB_COLUMNS]) {
    int filledValues[10];
    int filledCount = 0;
    int emptyCount = 0;
    int i;

    for (i = 0; i < cage.numCells; i++) {
        int val = cells[cage.cells[i].x][cage.cells[i].y];
        if (val != EMPTY) {
            filledValues[filledCount++] = val;
        } else {
            emptyCount++;
        }
    }

    if (cage.numCells == 1 || cage.op == '=') {
        if (filledCount == 1) {
            return filledValues[0] == cage.target;
        }
        return 1;
    }

    if (cage.op == '+') {
        int sum = 0;
        for (i = 0; i < filledCount; i++) {
            sum += filledValues[i];
        }
        if (emptyCount == 0) {
            return sum == cage.target;
        }
        if (sum + emptyCount * 1 > cage.target) return 0;
        if (sum + emptyCount * (MAX_VALUE - 1) < cage.target) return 0;
        return 1;
    }

    if (cage.op == '*') {
        int prod = 1;
        for (i = 0; i < filledCount; i++) {
            prod *= filledValues[i];
        }
        if (emptyCount == 0) {
            return prod == cage.target;
        }
        if (cage.target % prod != 0) return 0;
        return 1;
    }

    if (cage.op == '-') {
        if (emptyCount == 0) {
            int diff = abs(filledValues[0] - filledValues[1]);
            return diff == cage.target;
        }
        int v = filledValues[0];
        int canPlus = (v + cage.target < MAX_VALUE);
        int canMinus = (v - cage.target >= 1);
        return (canPlus || canMinus);
    }

    if (cage.op == '/') {
        if (emptyCount == 0) {
            int a = filledValues[0];
            int b = filledValues[1];
            if (a > b) {
                return (a % b == 0 && a / b == cage.target);
            } else {
                return (b % a == 0 && b / a == cage.target);
            }
        }
        int v = filledValues[0];
        int canMul = (v * cage.target < MAX_VALUE);
        int canDiv = (v % cage.target == 0 && v / cage.target >= 1);
        return (canMul || canDiv);
    }

    return 1;
}

List getAvailable(Coord pos, KenKen kenken) { 
    ListCoord relatedCells = getConstrains(kenken.constraints, pos); 
    int available[MAX_VALUE]; 
    int i; 

    for (i = 1; i < MAX_VALUE; i++) {
        available[i] = 1; 
    }

    for (i = 0; i < relatedCells.size; i++) { 
        Coord r_cell = relatedCells.data[i]; 
        int value = kenken.cells[r_cell.x][r_cell.y]; 
        if (value != EMPTY) {
            available[value] = 0; 
        }
    } 
    
    int cageIdx = kenken.cageMap[pos.x][pos.y];
    Cage cage = kenken.cages[cageIdx];

    List result; 
    initList(&result); 
    for (i = 1; i < MAX_VALUE; i++) {
        if (available[i]) {
            kenken.cells[pos.x][pos.y] = i;
            if (isCageValidPartial(cage, kenken.cells)) {
                appendList(&result, i); 
            }
            kenken.cells[pos.x][pos.y] = EMPTY;
        }
    }
    return result; 
} 

Coord getBestCell(KenKen kenken) { 
    int min = INF; 
    int i, j; 
    Coord result = {-1, -1}; 
    for (i = 0; i < NB_ROWS; i++) { 
        for (j = 0; j < NB_COLUMNS; j++) { 
            if (kenken.cells[i][j] == EMPTY) { 
                Coord pos = {i, j}; 
                int size = getAvailable(pos, kenken).size; 
                if (size < min) { 
                    min = size; 
                    result = pos; 
                } 
            } 
        } 
    } 
    return result; 
}

int explored = 0; 
 
int backtracking(KenKen *kenken) { 
    if (isComplete(*kenken)) {
        return 1; 
    }
    Coord pos = getBestCell(*kenken); 
    List available = getAvailable(pos, *kenken); 
    if (available.size == 0) {
        return 0; 
    }
    int i; 
    for (i = 0; i < available.size; i++) { 
        int value = available.data[i]; 
        kenken->cells[pos.x][pos.y] = value; 
        explored++; 
        if (backtracking(kenken)) {
            return 1; 
        }
        kenken->cells[pos.x][pos.y] = EMPTY; 
    } 
    return 0; 
}

KenKen solve(KenKen kenken) { 
    int i, j; 
    
    for (i = 0; i < NB_ROWS; i++) { 
        for (j = 0; j < NB_COLUMNS; j++) { 
            Coord pos = {i, j}; 
            addConstraints(pos, &kenken.constraints); 
        } 
    } 
    
    explored = 0; 
    
    if (backtracking(&kenken)) {
        printf("Solved\n"); 
    } else { 
        printf("Can not solve\n"); 
    }
    printf("Explored %d states\n", explored); 
    return kenken; 
}

int main() {
    KenKen kenken;
    initKenKen(&kenken);

    Coord c1[] = {{0, 0}, {0, 1}};
    addCage(&kenken, '/', 2, 2, c1);

    Coord c2[] = {{0, 2}, {1, 2}};
    addCage(&kenken, '+', 7, 2, c2);

    Coord c3[] = {{0, 3}};
    addCage(&kenken, '=', 4, 1, c3);

    Coord c4[] = {{1, 0}, {2, 0}};
    addCage(&kenken, '-', 1, 2, c4);

    Coord c5[] = {{1, 1}, {2, 1}};
    addCage(&kenken, '-', 3, 2, c5);

    Coord c6[] = {{1, 3}, {2, 3}};
    addCage(&kenken, '-', 2, 2, c6);

    Coord c7[] = {{2, 2}, {3, 2}, {3, 3}};
    addCage(&kenken, '*', 4, 3, c7);

    Coord c8[] = {{3, 0}, {3, 1}};
    addCage(&kenken, '-', 1, 2, c8);

    KenKen result = solve(kenken);
    printKenKen(result);

    return 0;
}
