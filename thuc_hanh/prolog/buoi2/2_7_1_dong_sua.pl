% =====================================================================
% BÀI 2.7.1: BÀI TOÁN ĐONG SỮA (3 BÌNH 8L, 5L, 3L)
% =====================================================================

% Trạng thái biểu diễn bằng danh sách [A, B, C]:
% A: số lít sữa trong bình 8L (0..8)
% B: số lít sữa trong bình 5L (0..5)
% C: số lít sữa trong bình 3L (0..3)

% --- 1. Đong từ bình 8L (A) sang bình 5L (B) ---
% Đổ hết bình 8L qua bình 5L mà bình 5L chưa vượt quá 5L:
pour([A1, B1, C1], [A2, B2, C2]) :-
    A1 > 0, B1 < 5,
    A1 + B1 =< 5,
    A2 = 0,
    B2 is A1 + B1,
    C2 = C1.
% Đổ đầy bình 5L, bình 8L vẫn còn thừa:
pour([A1, B1, C1], [A2, B2, C2]) :-
    A1 > 0, B1 < 5,
    A1 + B1 > 5,
    A2 is A1 + B1 - 5,
    B2 = 5,
    C2 = C1.

% --- 2. Đong từ bình 8L (A) sang bình 3L (C) ---
pour([A1, B1, C1], [A2, B2, C2]) :-
    A1 > 0, C1 < 3,
    A1 + C1 =< 3,
    A2 = 0,
    B2 = B1,
    C2 is A1 + C1.
pour([A1, B1, C1], [A2, B2, C2]) :-
    A1 > 0, C1 < 3,
    A1 + C1 > 3,
    A2 is A1 + C1 - 3,
    B2 = B1,
    C2 = 3.

% --- 3. Đong từ bình 5L (B) sang bình 3L (C) ---
pour([A1, B1, C1], [A2, B2, C2]) :-
    B1 > 0, C1 < 3,
    B1 + C1 =< 3,
    A2 = A1,
    B2 = 0,
    C2 is B1 + C1.
pour([A1, B1, C1], [A2, B2, C2]) :-
    B1 > 0, C1 < 3,
    B1 + C1 > 3,
    A2 = A1,
    B2 is B1 + C1 - 3,
    C2 = 3.

% --- 4. Đong từ bình 5L (B) sang bình 8L (A) ---
pour([A1, B1, C1], [A2, B2, C2]) :-
    B1 > 0, A1 < 8,
    A1 + B1 =< 8,
    A2 is A1 + B1,
    B2 = 0,
    C2 = C1.
pour([A1, B1, C1], [A2, B2, C2]) :-
    B1 > 0, A1 < 8,
    A1 + B1 > 8,
    A2 = 8,
    B2 is A1 + B1 - 8,
    C2 = C1.

% --- 5. Đong từ bình 3L (C) sang bình 8L (A) ---
pour([A1, B1, C1], [A2, B2, C2]) :-
    C1 > 0, A1 < 8,
    A1 + C1 =< 8,
    A2 is A1 + C1,
    B2 = B1,
    C2 = 0.
pour([A1, B1, C1], [A2, B2, C2]) :-
    C1 > 0, A1 < 8,
    A1 + C1 > 8,
    A2 = 8,
    B2 = B1,
    C2 is A1 + C1 - 8.

% --- 6. Đong từ bình 3L (C) sang bình 5L (B) ---
pour([A1, B1, C1], [A2, B2, C2]) :-
    C1 > 0, B1 < 5,
    B1 + C1 =< 5,
    A2 = A1,
    B2 is B1 + C1,
    C2 = 0.
pour([A1, B1, C1], [A2, B2, C2]) :-
    C1 > 0, B1 < 5,
    B1 + C1 > 5,
    A2 = A1,
    B2 = 5,
    C2 is B1 + C1 - 5.


% --- Tìm đường đi từ trạng thái bắt đầu S đến trạng thái đích G ---
member1(X, [X|_]).
member1(X, [Y|T]) :-
    X \= Y,
    member1(X, T).

find_path(S, G, P, Path) :-
    S = G,
    Path = P.
find_path(S, G, P, Path) :-
    S \= G,
    pour(S, X),
    \+ member1(X, P),
    find_path(X, G, [X|P], Path).

% Hàm tiện ích gọi gọn với 3 tham số find_path(S, G, Path)
find_path(S, G, Path) :-
    find_path(S, G, [S], Path).

/* ====================================================================
   CHẠY THỬ:
   | ?- pour([8, 0, 0], X).
   => X = [3, 5, 0] ;
      X = [5, 0, 3]

   | ?- find_path([8, 0, 0], [4, 4, 0], [[8, 0, 0]], Path).
   ==================================================================== */
