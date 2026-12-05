% =====================================================================
% BÀI 2.7.3: BÀI TOÁN QUA SÔNG 2 (3 ÔNG CHỒNG GHEN)
% =====================================================================

% Biểu diễn trạng thái: [C1, V1, C2, V2, C3, V3, T]
% 0: bờ trái, 1: bờ phải
% Trạng thái bắt đầu: [1, 1, 1, 1, 1, 1, 1]
% Trạng thái kết thúc: [0, 0, 0, 0, 0, 0, 0]

% Đổi bờ (0 <-> 1)
doi_bo(1, 0).
doi_bo(0, 1).

% Kiểm tra an toàn cho 1 người vợ V (chồng là C, hai người đàn ông khác là M1, M2):
% An toàn nếu: vợ ở cùng bờ với chồng (V =:= C), HOẶC cả 2 ông chồng kia đều ở bờ khác (V =\= M1 và V =\= M2).
an_toan_vo(C, V, _, _) :-
    V =:= C, !.
an_toan_vo(_, V, M1, M2) :-
    V =\= M1,
    V =\= M2.

% Kiểm tra toàn bộ trạng thái hợp lệ (cả 3 người vợ đều an toàn)
valid([C1, V1, C2, V2, C3, V3, _]) :-
    an_toan_vo(C1, V1, C2, C3),
    an_toan_vo(C2, V2, C1, C3),
    an_toan_vo(C3, V3, C1, C2).


% --- CÁC PHÉP DI CHUYỂN (Thuyền chở 1 hoặc 2 người đang ở cùng bờ T với thuyền) ---

% Nhóm 1: Chở 1 người qua sông (6 trường hợp)
move([C1, V1, C2, V2, C3, V3, T], [TT, V1, C2, V2, C3, V3, TT]) :-
    C1 =:= T, doi_bo(T, TT), valid([TT, V1, C2, V2, C3, V3, TT]).
move([C1, V1, C2, V2, C3, V3, T], [C1, TT, C2, V2, C3, V3, TT]) :-
    V1 =:= T, doi_bo(T, TT), valid([C1, TT, C2, V2, C3, V3, TT]).
move([C1, V1, C2, V2, C3, V3, T], [C1, V1, TT, V2, C3, V3, TT]) :-
    C2 =:= T, doi_bo(T, TT), valid([C1, V1, TT, V2, C3, V3, TT]).
move([C1, V1, C2, V2, C3, V3, T], [C1, V1, C2, TT, C3, V3, TT]) :-
    V2 =:= T, doi_bo(T, TT), valid([C1, V1, C2, TT, C3, V3, TT]).
move([C1, V1, C2, V2, C3, V3, T], [C1, V1, C2, V2, TT, V3, TT]) :-
    C3 =:= T, doi_bo(T, TT), valid([C1, V1, C2, V2, TT, V3, TT]).
move([C1, V1, C2, V2, C3, V3, T], [C1, V1, C2, V2, C3, TT, TT]) :-
    V3 =:= T, doi_bo(T, TT), valid([C1, V1, C2, V2, C3, TT, TT]).

% Nhóm 2: Chở 1 cặp vợ chồng qua sông (3 trường hợp)
move([C1, V1, C2, V2, C3, V3, T], [TT, TT, C2, V2, C3, V3, TT]) :-
    C1 =:= T, V1 =:= T, doi_bo(T, TT), valid([TT, TT, C2, V2, C3, V3, TT]).
move([C1, V1, C2, V2, C3, V3, T], [C1, V1, TT, TT, C3, V3, TT]) :-
    C2 =:= T, V2 =:= T, doi_bo(T, TT), valid([C1, V1, TT, TT, C3, V3, TT]).
move([C1, V1, C2, V2, C3, V3, T], [C1, V1, C2, V2, TT, TT, TT]) :-
    C3 =:= T, V3 =:= T, doi_bo(T, TT), valid([C1, V1, C2, V2, TT, TT, TT]).

% Nhóm 3: Chở 2 ông chồng qua sông (3 trường hợp)
move([C1, V1, C2, V2, C3, V3, T], [TT, V1, TT, V2, C3, V3, TT]) :-
    C1 =:= T, C2 =:= T, doi_bo(T, TT), valid([TT, V1, TT, V2, C3, V3, TT]).
move([C1, V1, C2, V2, C3, V3, T], [TT, V1, C2, V2, TT, V3, TT]) :-
    C1 =:= T, C3 =:= T, doi_bo(T, TT), valid([TT, V1, C2, V2, TT, V3, TT]).
move([C1, V1, C2, V2, C3, V3, T], [C1, V1, TT, V2, TT, V3, TT]) :-
    C2 =:= T, C3 =:= T, doi_bo(T, TT), valid([C1, V1, TT, V2, TT, V3, TT]).

% Nhóm 4: Chở 2 bà vợ qua sông (3 trường hợp)
move([C1, V1, C2, V2, C3, V3, T], [C1, TT, C2, TT, C3, V3, TT]) :-
    V1 =:= T, V2 =:= T, doi_bo(T, TT), valid([C1, TT, C2, TT, C3, V3, TT]).
move([C1, V1, C2, V2, C3, V3, T], [C1, TT, C2, V2, C3, TT, TT]) :-
    V1 =:= T, V3 =:= T, doi_bo(T, TT), valid([C1, TT, C2, V2, C3, TT, TT]).
move([C1, V1, C2, V2, C3, V3, T], [C1, V1, C2, TT, C3, TT, TT]) :-
    V2 =:= T, V3 =:= T, doi_bo(T, TT), valid([C1, V1, C2, TT, C3, TT, TT]).

% (Lưu ý: Chở 1 ông chồng và vợ người khác trên thuyền không thể xảy ra vì trên thuyền
% người vợ đó ở cùng người đàn ông khác mà không có chồng mình đi cùng -> vi phạm luật ghen.
% Tuy nhiên kể cả nếu cho phép trên thuyền thì khi cập bến valid/1 cũng kiểm tra chặt chẽ).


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
   | ?- find_path([1,1,1,1,1,1,1], [0,0,0,0,0,0,0], [[1,1,1,1,1,1,1]], P).
   ==================================================================== */
