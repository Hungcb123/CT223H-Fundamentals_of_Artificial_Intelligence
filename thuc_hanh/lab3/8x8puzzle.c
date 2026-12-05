#include <stdio.h>
#include <stdlib.h>

#define NB_ROWS 9 
#define NB_COLUMNS 9 
#define MAX_VALUE 10 
#define EMPTY 0 
#define AREA_SQUARE_SIZE 3 
#define INF 999999 
#define MAX_LENGTH 100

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
    return NB_ROWS * coord.x + coord.y; 
} 

Coord toCoord(int vertex) { 
    Coord coord; 
    coord.x = vertex / NB_ROWS; 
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
    int cells[NB_ROWS][NB_COLUMNS]; 
    Constraints constraints; 
} Sudoku; 

void initSudoku(Sudoku *sudoku) { 
    int i, j; 
    for (i = 0; i < NB_ROWS; i++) {
        for (j = 0; j < NB_COLUMNS; j++) {
            sudoku->cells[i][j] = EMPTY; 
        }
    }
    initConstraints(&sudoku->constraints); 
} 

void initSudokuWithValues(Sudoku *sudoku, int inputs[NB_ROWS][NB_COLUMNS]) { 
    int i, j; 
    for (i = 0; i < NB_ROWS; i++) {
        for (j = 0; j < NB_COLUMNS; j++) {
            sudoku->cells[i][j] = inputs[i][j]; 
        }
    }
    initConstraints(&sudoku->constraints); 
} 

void printSudoku(Sudoku sudoku) { 
    int i, j; 
    printf("Sudoku:\n"); 
    for (i = 0; i < NB_ROWS; i++) { 
        if (i % AREA_SQUARE_SIZE == 0) {
            printf("-------------------------\n"); 
        }
        for (j = 0; j < NB_COLUMNS; j++) { 
            if (j % AREA_SQUARE_SIZE == 0) {
                printf("| "); 
            }
            printf("%d ", sudoku.cells[i][j]); 
        } 
        printf("|\n"); 
    } 
    printf("-------------------------\n"); 
} 

int isComplete(Sudoku sudoku) { 
    int i, j; 
    for (i = 0; i < NB_ROWS; i++) {
        for (j = 0; j < NB_COLUMNS; j++) {
            if (sudoku.cells[i][j] == EMPTY) {
                return 0; 
            }
        }
    }
    return 1; 
} 

void addConstraints(Coord pos, Constraints *c) { 
    int row = pos.x; 
    int col = pos.y; 
    int i, j; 
    
    /* Constraint theo cot */ 
    for (i = 0; i < NB_ROWS; i++) { 
        if (i != row) { 
            Coord neighbor = {i, col}; 
            addConstraint(c, pos, neighbor); 
        } 
    } 
    
    /* Constraint theo hang */ 
    for (i = 0; i < NB_COLUMNS; i++) { 
        if (i != col) { 
            Coord neighbor = {row, i}; 
            addConstraint(c, pos, neighbor); 
        } 
    } 
    
    /* Constraint theo khoi 3x3 */ 
    int startX = (row / AREA_SQUARE_SIZE) * AREA_SQUARE_SIZE; 
    int startY = (col / AREA_SQUARE_SIZE) * AREA_SQUARE_SIZE; 
    for (i = 0; i < AREA_SQUARE_SIZE; i++) { 
        for (j = 0; j < AREA_SQUARE_SIZE; j++) { 
            int x = startX + i; 
            int y = startY + j; 
            if (x != row || y != col) { 
                Coord neighbor = {x, y}; 
                addConstraint(c, pos, neighbor); 
            } 
        } 
    } 
}  

// Cấu trúc danh sách lưu trữ số nguyên
typedef struct {
    int data[MAX_LENGTH];
    int size;
} List;

// Khởi tạo danh sách rỗng
void initList(List *list) {
    list->size = 0;
}

// Thêm một phần tử vào danh sách
void appendList(List *list, int value) {
    list->data[list->size++] = value;
}

List getAvailable(Coord pos, Sudoku sudoku) { 
    ListCoord relatedCells = getConstrains(sudoku.constraints, pos); 
    int available[MAX_VALUE]; 
    int i; 
    for (i = 1; i < MAX_VALUE; i++) {
        available[i] = 1; 
    }
    for (i = 0; i < relatedCells.size; i++) { 
        Coord r_cell = relatedCells.data[i]; 
        int value = sudoku.cells[r_cell.x][r_cell.y]; 
        if (value != EMPTY) {
            available[value] = 0; 
        }
    } 
    List result; 
    initList(&result); 
    for (i = 1; i < MAX_VALUE; i++) {
        if (available[i]) {
            appendList(&result, i); 
        }
    }
    return result; 
} 

Coord getBestCell(Sudoku sudoku) { 
    int min = INF; 
    int i, j; 
    Coord result = {-1, -1}; 
    for (i = 0; i < NB_ROWS; i++) { 
        for (j = 0; j < NB_COLUMNS; j++) { 
            if (sudoku.cells[i][j] == EMPTY) { 
                Coord pos = {i, j}; 
                int size = getAvailable(pos, sudoku).size; 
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
 
int backtracking(Sudoku *sudoku) { 
    if (isComplete(*sudoku)) {
        return 1; 
    }
    Coord pos = getBestCell(*sudoku); 
    List available = getAvailable(pos, *sudoku); 
    if (available.size == 0) {
        return 0; 
    }
    int i; 
    for (i = 0; i < available.size; i++) { 
        int value = available.data[i]; 
        sudoku->cells[pos.x][pos.y] = value; 
        explored++; 
        if (backtracking(sudoku)) {
            return 1; 
        }
        sudoku->cells[pos.x][pos.y] = EMPTY; 
    } 
    return 0; 
}

Sudoku solve(Sudoku sudoku) { 
    int i, j; 
    
    /* constraint graph */ 
    for (i = 0; i < NB_ROWS; i++) { 
        for (j = 0; j < NB_COLUMNS; j++) { 
            Coord pos = {i, j}; 
            addConstraints(pos, &sudoku.constraints); 
        } 
    } 
    
    explored = 0; 
    
    if (backtracking(&sudoku)) {
        printf("Solved\n"); 
    } else { 
        printf("Can not solve\n"); 
    }
    printf("Explored %d states\n", explored); 
    return sudoku; 
}


int inputs1[NB_ROWS][NB_COLUMNS] = {
    {0, 6, 1, 0, 0, 7, 0, 0, 3},
    {0, 9, 2, 0, 0, 3, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0},
    {0, 0, 8, 5, 3, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 5, 0, 4},
    {5, 0, 0, 0, 0, 8, 0, 0, 0},
    {0, 4, 0, 0, 0, 0, 0, 0, 1},
    {0, 0, 0, 1, 6, 9, 7, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0}
};

int main() {
    Sudoku sudoku;
    initSudokuWithValues(&sudoku, inputs1); // 1. Nạp đề bài
    Sudoku result = solve(sudoku);           // 2. Kêu giải
    printSudoku(result);                     // 3. In kết quả
    return 0;
}