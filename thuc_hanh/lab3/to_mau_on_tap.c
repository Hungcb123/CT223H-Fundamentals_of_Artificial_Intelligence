/*
 * ON TAP CSP: TO MAU BAN DO AUSTRALIA
 * Bien: WA, NT, SA, Q, NSW, V, T.
 * Mien: 1 = Do, 2 = Xanh, 3 = Vang. EMPTY = 0: chua to.
 * Rang buoc: hai vung chung bien gioi phai khac mau.
 * T la dao, khong co vung ke trong bai nay.
 *
 * Tu dien 4 ham TODO theo thu tu:
 *   1. addConstraints
 *   2. getAvailable
 *   3. getBestVertex
 *   4. backtracking
 *
 * Bien dich: gcc -std=c11 -Wall -Wextra to_mau_on_tap.c -o to_mau
 * Chay tren PowerShell: .\to_mau.exe
 * Khung chua dien se dung va bao ten ham can hoan thanh.
 * Khong can tim dung mot cach to cu the; chi can moi canh khac mau.
 */

#include <stdio.h>
#include <stdlib.h>

#define NB_VERTICES 7
#define NB_COLORS 3
#define EMPTY 0
#define INF 999999

enum { WA, NT, SA, Q, NSW, V, T };

const char *REGION_NAMES[NB_VERTICES] = {
    "WA", "NT", "SA", "Q", "NSW", "V", "T"
};
const char *COLOR_NAMES[NB_COLORS + 1] = {
    "Chua to", "Do", "Xanh", "Vang"
};

typedef struct {
    int data[NB_COLORS];
    int size;
} List;

typedef struct {
    int data[NB_VERTICES][NB_VERTICES];
    int n;
} Constraints;

typedef struct {
    int colors[NB_VERTICES];
    Constraints constraints;
} Map;

int explored = 0;

void initList(List *list) {
    list->size = 0;
}

void appendList(List *list, int value) {
    list->data[list->size++] = value;
}

void initConstraints(Constraints *c) {
    c->n = NB_VERTICES;
    for (int i = 0; i < NB_VERTICES; i++)
        for (int j = 0; j < NB_VERTICES; j++)
            c->data[i][j] = 0;
}

int addConstraint(Constraints *c, int u, int v) {
    if (c->data[u][v] != 0)
        return 0;
    c->data[u][v] = 1;
    c->data[v][u] = 1;
    return 1;
}

void initMap(Map *map) {
    for (int i = 0; i < NB_VERTICES; i++)
        map->colors[i] = EMPTY;
    initConstraints(&map->constraints);
}

void unfinished(const char *functionName) {
    fprintf(stderr, "Chua hoan thanh ham %s. Hay dien TODO.\n", functionName);
    exit(EXIT_FAILURE);
}

/* TODO 1: TAO DO THI RANG BUOC
 * Goi addConstraint cho 9 cap vung chung bien gioi:
 * WA-NT, WA-SA, NT-SA, NT-Q, SA-Q, SA-NSW, SA-V, Q-NSW, NSW-V.
 * Khong them canh cho T. Ham addConstraint da them ca hai chieu.
 */
void addConstraints(Constraints *c) {
    /* Viet code cua may o day, xoa dong unfinished va (void)c. */

    (void)c;
    unfinished("addConstraints");
}

/* TODO 2: TIM MIEN GIA TRI HOP LE CUA MOT VUNG CHUA TO
 * Dau vao: chi so vertex va ban do hien tai.
 * Dau ra: List chua cac mau co the gan cho vertex.
 * Mau cua vung ke da to khong duoc xuat hien trong ket qua.
 * Vung ke chua to khong cam mau nao. Khong thay doi map.
 * Co the dung initList, appendList.
 * Tu kiem tra sau khi TODO 1 xong:
 *   - Ban do rong: getAvailable(WA, map) co 3 mau.
 *   - Gan WA = 1: mien cua NT va SA con {2, 3}.
 *   - Gan them NT = 2: mien cua SA con {3}.
 *   - Mien cua T van co ca 3 mau.
 */
List getAvailable(int vertex, Map map) {
    /* Viet code cua may o day. */

    (void)vertex;
    (void)map;
    unfinished("getAvailable");
    List result = {{0}, 0};
    return result;
}

/* TODO 3: CHON VUNG TOT NHAT THEO MRV
 * Tuong duong getBestCell cua Sudoku, nhung bien la vung tren ban do.
 * Chi xet vung chua to. Chon vung co mien hop le nho nhat.
 * Neu bang nhau: chon vung co chi so nho hon.
 * Mien rong van phai duoc xet, de phat hien nhanh ngo cut.
 * Tra -1 neu tat ca cac vung da to. Khong thay doi map.
 * Tu kiem tra: ban do rong chon WA; sau WA = 1 chon NT.
 */
int getBestVertex(Map map) {
    /* Viet code cua may o day. */

    (void)map;
    unfinished("getBestVertex");
    return -1;
}

/* Chi kiem tra da gan het bien.
 * Khi quay lui chi gan mau tu getAvailable, cac rang buoc duoc bao toan.
 */
int isComplete(Map map) {
    for (int i = 0; i < NB_VERTICES; i++)
        if (map.colors[i] == EMPTY)
            return 0;
    return 1;
}

/* TODO 4: QUAY LUI
 * Tra 1 neu tim duoc nghiem va giu nghiem trong *map, nguoc lai tra 0.
 * Can xu ly: dieu kien dung, chon bien, mien rong, thu mau, de quy,
 * va hoan tac khi nhanh thu that bai.
 * Tang explored moi lan thu gan mot mau.
 * Dung cac ham isComplete, getBestVertex, getAvailable da co.
 */
int backtracking(Map *map) {
    /* Viet code cua may o day. */

    (void)map;
    unfinished("backtracking");
    return 0;
}

void printMap(Map map) {
    for (int i = 0; i < NB_VERTICES; i++)
        printf("%-3s: %s\n", REGION_NAMES[i], COLOR_NAMES[map.colors[i]]);
}

/* Kiem tra ket qua sau khi giai; khong tham gia tim kiem. */
int isValidSolution(Map map) {
    for (int i = 0; i < NB_VERTICES; i++) {
        if (map.colors[i] < 1 || map.colors[i] > NB_COLORS)
            return 0;
        for (int j = i + 1; j < NB_VERTICES; j++)
            if (map.constraints.data[i][j] && map.colors[i] == map.colors[j])
                return 0;
    }
    return 1;
}

int main(void) {
    Map map;
    initMap(&map);
    addConstraints(&map.constraints);

    /* Phat hien TODO 1 bi bo trong hoac thieu canh. */
    const int edges[9][2] = {
        {WA, NT}, {WA, SA}, {NT, SA}, {NT, Q}, {SA, Q},
        {SA, NSW}, {SA, V}, {Q, NSW}, {NSW, V}
    };
    for (int i = 0; i < 9; i++) {
        int u = edges[i][0], v = edges[i][1];
        if (!map.constraints.data[u][v] || !map.constraints.data[v][u]) {
            fprintf(stderr, "Thieu rang buoc %s - %s.\n",
                    REGION_NAMES[u], REGION_NAMES[v]);
            return EXIT_FAILURE;
        }
    }

    printf("Ban do ban dau:\n");
    printMap(map);
    explored = 0;

    if (backtracking(&map)) {
        if (!isValidSolution(map)) {
            fprintf(stderr, "Ket qua chua hop le. Kiem tra lai cac TODO.\n");
            return EXIT_FAILURE;
        }
        printf("\nTim duoc cach to hop le:\n");
        printMap(map);
    } else {
        printf("\nKhong tim duoc nghiem. Ban do nay co nghiem voi 3 mau; "
               "hay kiem tra lai cac TODO.\n");
        return EXIT_FAILURE;
    }

    printf("So lan thu gan mau: %d\n", explored);
    return EXIT_SUCCESS;
}
