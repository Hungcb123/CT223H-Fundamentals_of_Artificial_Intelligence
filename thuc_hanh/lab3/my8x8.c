#include <stdio.h>
#include <stdlib.h>


#define NB_ROWS 9
#define NB_COLUMNS 9
#define EMPTY 0
#define AREA_SQUARE_SIZE 3
typedef struct Coord {
    int x,y;
} Coord;

typedef struct ListCoord{
    Coord data[1000];
    int size;
} ListCoord;

void initListCoord(ListCoord *listCoord){
    listCoord->size = -1;
}

void appendListCoord(Coord c, ListCoord *listCoord){
    listCoord->size++;
    listCoord->data[listCoord->size] = c;
}

typedef struct Constraints {
    int data[NB_ROWS * NB_ROWS][NB_COLUMNS * NB_COLUMNS];
    int n;
} Constraints;

typedef struct List{
    int array[1000];
    int n;
} List;

void initList(List *list){
    list->n = 0;
}

void appendList(List *list, int value){
    list->array[list->n] = value;
    list->n++;
}

typedef struct Sudoku {
    int cell[NB_ROWS][NB_COLUMNS];
    Constraints constraints;
} Sudoku;

int toIndex(Coord coord){
    return NB_ROWS * coord.x + coord.y;
}

int addConstraint(Constraints *c, Coord source, Coord targer){
    int u = toIndex(source);
    int v = toIndex(targer);
    if(c->data[u][v] == 0){
        c->data[u][v] = 1;
        c->data[v][u] = 1;
        return 1;
    }
    return 0;
}

void initConstraints(Constraints *c){
    int i, j; 
    for (i = 0; i < NB_ROWS * NB_COLUMNS; i++) {
        for (j = 0; j < NB_ROWS * NB_COLUMNS; j++) {
            c->data[i][j] = 0;
        }
    }
    c->n = NB_ROWS * NB_COLUMNS; 
}

void initSudokuWithValues(Sudoku *sudoku, int inputs[NB_ROWS][NB_COLUMNS]){
    int i, j;
    for (i = 0; i < NB_ROWS; i++) {
        for (j = 0; j < NB_COLUMNS; j++) {
            sudoku->cell[i][j] = inputs[i][j];
        }
    }
    initConstraints(&sudoku->constraints);
}


void addConstraints(Coord coord, Constraints *c){

    int row = coord.x;
    int column = coord.y;
    
    int i, j;

    //Theo hang
    for(i = 0; i < NB_COLUMNS; i++){
        if(i != row){
            Coord neighbor = {row, i};
            addConstraint(c, coord, neighbor);
        }
    }

    //Theo cot
    for(j = 0; j < NB_ROWS; j++){
        if(j != column){
            Coord neighbor = {j, column};
            addConstraint(c, coord, neighbor);
        }
    }

    int startX = (row / AREA_SQUARE_SIZE) * AREA_SQUARE_SIZE;
    int startY = (column / AREA_SQUARE_SIZE) * AREA_SQUARE_SIZE;

    for(i = 0; i < AREA_SQUARE_SIZE; i++){
        for(j = 0; j < AREA_SQUARE_SIZE; j++){
            int x = startX+i;
            int y = startY+j;
            if(x != row || y != column){
                Coord t = {x, y};
                addConstraint(c, coord, t);
            }
        }
    }

}


Coord toCoordinate(int index){
    Coord coord;
    coord.x = index/NB_ROWS;
    coord.y = index%NB_ROWS;
    return coord;
}

ListCoord getConstraints(Constraints c, Coord coord){
    int index = toIndex(coord);
    ListCoord result;
    initListCoord(&result);
    for(int i = 0; i < NB_COLUMNS*NB_COLUMNS; i++){
        if(c.data[index][i] == 1){
            Coord temp = toCoordinate(i);
            appendListCoord(temp, &result);
        }
    }
    return result;
}

List getAvailable(Coord pos, Sudoku sudoku){
    //dung tu 1 toi 9, bo 0 
    int count[10] = {1, 1, 1, 1, 1, 1, 1, 1, 1, 1};
    
    ListCoord lc = getConstraints(sudoku.constraints, pos);
    for(int i = 0; i <= lc.size; i++){
        Coord temp = lc.data[i];
        if(count[sudoku.cell[temp.x][temp.y]] == 1){
            count[sudoku.cell[temp.x][temp.y]] = 0;
        }
    }
    
    List res;
    initList(&res);
    for(int j = 1; j < 10; j++){
        if(count[j] == 1){
            appendList(&res, j);
        }
    }
    return res;
}

Coord getBestCell(Sudoku sudoku){
    int min = 1000;
    Coord cor;
    for(int i = 0 ; i < NB_ROWS; i++){
        for(int j = 0; j < NB_COLUMNS; j++){
            if(sudoku.cell[i][j] == EMPTY){
                Coord pos = {i, j};
                List avai = getAvailable(pos, sudoku);
                if(avai.n < min){
                    cor = pos;
                    min = avai.n;
                }
            }
        }
    }
    return cor;
}

int isComplete(Sudoku sudoku){
    for(int i = 0; i < NB_ROWS; i++){
        for(int j = 0; j < NB_COLUMNS; j++){
            if(sudoku.cell[i][j] == EMPTY){
                return 0;
            }
        }
    }
    return 1;
}

int explored = 0;

int backTracking(Sudoku *sudoku){
    if(isComplete(*sudoku)){
        return 1;
    }

    Coord pos = getBestCell(*sudoku);
    List available = getAvailable(pos, *sudoku);
    if(available.n == 0){
        return 0;
    }
    int i;
    for(i = 0; i < available.n; i++){
        int value = available.array[i];
        sudoku->cell[pos.x][pos.y] = value;
        explored++;
        if(backTracking(sudoku)){
            return 1;
        }
        sudoku->cell[pos.x][pos.y] = EMPTY;
    }
    return 0;
}


Sudoku solve(Sudoku sudoku){

    for(int i = 0; i < NB_ROWS; i++){
        for(int j = 0; j < NB_COLUMNS; j++){
            Coord temp = {i, j};
            addConstraints(temp, &(sudoku.constraints));
        }
    }

    if(backTracking(&sudoku)){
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
            printf("%d ", sudoku.cell[i][j]);
        }
        printf("|\n");
    }
    printf("-------------------------\n");
}

int main() {
    Sudoku sudoku;
    initSudokuWithValues(&sudoku, inputs1); // 1. Nạp đề bài
    Sudoku result = solve(sudoku);           // 2. Kêu giải
    printSudoku(result);                     // 3. In kết quả
    return 0;
}