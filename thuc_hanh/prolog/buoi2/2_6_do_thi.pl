% =====================================================================
% BÀI 2.6: ĐỒ THỊ
% =====================================================================

% --- PHẦN 1: BIỂU DIỄN ĐỒ THỊ BẰNG CÁC MỆNH ĐỀ edge/2 ---
edge(1, 2).
edge(1, 5).
edge(2, 3).
edge(2, 5).
edge(3, 4).
edge(4, 5).
edge(4, 6).
edge(7, 8).

% Đồ thị vô hướng
canh(X, Y) :- edge(X, Y) ; edge(Y, X).

% Vị từ kiểm tra phần tử thuộc danh sách
member1(X, [X|_]).
member1(X, [Y|T]) :-
    X \= Y,
    member1(X, T).

% Kiểm tra đường đi tránh lặp đỉnh
co_duong_di(Y, Y, _).
co_duong_di(X, Y, P) :-
    canh(X, Z),
    \+ member1(Z, P),
    co_duong_di(Z, Y, [Z|P]).

lien_thong(X, Y) :-
    co_duong_di(X, Y, [X]).


% --- PHẦN 2: BIỂU DIỄN ĐỒ THỊ NHƯ DỮ LIỆU (DANH SÁCH ĐỈNH V & CẠNH E) ---
canh(X, Y, [[X, Y] | _]).
canh(X, Y, [[Y, X] | _]).
canh(X, Y, [_ | T]) :-
    canh(X, Y, T).

co_duong_di(_, Y, Y, _).
co_duong_di(E, X, Y, P) :-
    canh(X, Z, E),
    \+ member1(Z, P),
    co_duong_di(E, Z, Y, [Z|P]).

% Hỗ trợ cả lien_thong(E, X, Y) và lien_thong(V, E, X, Y) theo đề bài
lien_thong(E, X, Y) :-
    co_duong_di(E, X, Y, [X]).

lien_thong(V, E, X, Y) :-
    member1(X, V),
    member1(Y, V),
    co_duong_di(E, X, Y, [X]).


% --- PHẦN 3: BÀI TẬP NÂNG CAO ---

% 1. Đếm số bộ phận liên thông của đồ thị: connected_parts(V, E, N) / connected_part(V, E, N)
% Lọc ra các đỉnh trong T KHÔNG liên thông với đỉnh U
loc_khong_lien_thong(_, [], _, []).
loc_khong_lien_thong(U, [H|T], E, V1) :-
    lien_thong(E, U, H), !,
    loc_khong_lien_thong(U, T, E, V1).
loc_khong_lien_thong(U, [H|T], E, [H|V1]) :-
    loc_khong_lien_thong(U, T, E, V1).

connected_parts([], _, 0).
connected_parts([U|T], E, N) :-
    loc_khong_lien_thong(U, T, E, V1),
    connected_parts(V1, E, N1),
    N is N1 + 1.

% Tên thay thế theo đề bài (đề ghi cả connected_part và connected_parts)
connected_part(V, E, N) :-
    connected_parts(V, E, N).


% 2. Tìm đường đi từ X đến Y và lưu kết quả trong P: find_path(E, X, Y, P)
dao_nguoc([], Acc, Acc).
dao_nguoc([H|T], Acc, R) :-
    dao_nguoc(T, [H|Acc], R).

tim_duong(_, Y, Y, Visited, P) :-
    dao_nguoc(Visited, [], P).
tim_duong(E, X, Y, Visited, P) :-
    X \= Y,
    canh(X, Z, E),
    \+ member1(Z, Visited),
    tim_duong(E, Z, Y, [Z|Visited], P).

find_path(E, X, Y, P) :-
    tim_duong(E, X, Y, [X], P).

/* ====================================================================
   CHẠY THỬ:
   | ?- lien_thong(1, 4).         % yes
   | ?- lien_thong(8, 9).         % no

   | ?- lien_thong([[1,2],[1,5],[2,3],[2,5],[3,4],[4,5],[4,6],[7,8]], 1, 8).  % no
   | ?- lien_thong([[1,2],[1,5],[2,3],[2,5],[3,4],[4,5],[4,6],[7,8]], 7, 8).  % yes

   | ?- connected_parts([1,2,3,4,5,6,7,8,9], [[1,2],[1,5],[2,3],[2,5],[3,4],[4,5],[4,6],[7,8]], N).
   => N = 3

   | ?- find_path([[1,2],[1,5],[2,3],[2,5],[3,4],[4,5],[4,6],[7,8]], 1, 6, P).
   => P = [1, 2, 3, 4, 6]
   ==================================================================== */
