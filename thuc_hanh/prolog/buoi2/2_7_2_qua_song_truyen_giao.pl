% =====================================================================
% BÀI 2.7.2: BÀI TOÁN QUA SÔNG 1 (3 NHÀ TRUYỀN GIÁO & 3 KẺ ĂN THỊT NGƯỜI)
% =====================================================================

% Trạng thái [G, A, T]:
% G: số nhà truyền giáo ở bờ phải (0..3)
% A: số kẻ ăn thịt người ở bờ phải (0..3)
% T: vị trí thuyền (0: bờ trái, 1: bờ phải)
% Trạng thái bắt đầu: [3, 3, 1]
% Trạng thái đích:    [0, 0, 0]

% Kiểm tra trạng thái hợp lệ ở cả 2 bờ:
valid(0, _).
valid(3, _).
valid(G, A) :-
    G > 0, G < 3,
    G >= A,
    (3 - G) >= (3 - A).

% --- 1. Đưa 2 nhà truyền giáo ---
% Từ bờ phải sang trái:
move([G1, A, 1], [G2, A, 0]) :-
    G1 > 1,
    G2 is G1 - 2,
    valid(G2, A).
% Từ bờ trái sang phải:
move([G1, A, 0], [G2, A, 1]) :-
    G1 < 2,
    G2 is G1 + 2,
    valid(G2, A).

% --- 2. Đưa 1 nhà truyền giáo ---
% Từ bờ phải sang trái:
move([G1, A, 1], [G2, A, 0]) :-
    G1 > 0,
    G2 is G1 - 1,
    valid(G2, A).
% Từ bờ trái sang phải:
move([G1, A, 0], [G2, A, 1]) :-
    G1 < 3,
    G2 is G1 + 1,
    valid(G2, A).

% --- 3. Đưa 1 nhà truyền giáo và 1 kẻ ăn thịt người ---
% Từ bờ phải sang trái:
move([G1, A1, 1], [G2, A2, 0]) :-
    G1 > 0, A1 > 0,
    G2 is G1 - 1,
    A2 is A1 - 1,
    valid(G2, A2).
% Từ bờ trái sang phải:
move([G1, A1, 0], [G2, A2, 1]) :-
    G1 < 3, A1 < 3,
    G2 is G1 + 1,
    A2 is A1 + 1,
    valid(G2, A2).

% --- 4. Đưa 2 kẻ ăn thịt người ---
% Từ bờ phải sang trái:
move([G, A1, 1], [G, A2, 0]) :-
    A1 > 1,
    A2 is A1 - 2,
    valid(G, A2).
% Từ bờ trái sang phải:
move([G, A1, 0], [G, A2, 1]) :-
    A1 < 2,
    A2 is A1 + 2,
    valid(G, A2).

% --- 5. Đưa 1 kẻ ăn thịt người ---
% Từ bờ phải sang trái:
move([G, A1, 1], [G, A2, 0]) :-
    A1 > 0,
    A2 is A1 - 1,
    valid(G, A2).
% Từ bờ trái sang phải:
move([G, A1, 0], [G, A2, 1]) :-
    A1 < 3,
    A2 is A1 + 1,
    valid(G, A2).


% --- Tìm đường đi ---
member1(X, [X|_]).
member1(X, [Y|T]) :-
    X \= Y,
    member1(X, T).

find_path(S, G, P, Path) :-
    S = G,
    Path = P.
find_path(S, G, P, Path) :-
    S \= G,
    move(S, X),
    \+ member1(X, P),
    find_path(X, G, [X|P], Path).

find_path(S, G, Path) :-
    find_path(S, G, [S], Path).

/* ====================================================================
   CHẠY THỬ:
   | ?- find_path([3, 3, 1], [0, 0, 0], [[3, 3, 1]], P).
   => P = [[0,0,0],[1,1,1],[0,1,0],[0,3,1],[0,2,0],[2,2,1],[1,1,0],[3,1,1],[3,0,0],[3,2,1],[2,2,0],[3,3,1]]
   ==================================================================== */
