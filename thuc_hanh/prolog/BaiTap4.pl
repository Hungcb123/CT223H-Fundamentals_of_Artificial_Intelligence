% PHẦN 4 — LÀM VIỆC VỚI DANH SÁCH


% 4.1. thempt(L1, X, L2): thêm phần tử X vào cuối danh sách L1 tạo thành danh sách L2.

thempt([], X, [X]).
thempt([H|T], X, [H|T1]) :-
    thempt(T, X, T1).


% 4.2. noids(L1, L2, L3): nối hai danh sách L1 và L2 tạo thành danh sách L3.

noids([], L2, L2).
noids([H|T], L2, [H|T3]) :-
    noids(T, L2, T3).


% 4.3. ptvtle(L, KQ): lấy các phần tử ở vị trí lẻ của danh sách L (vị trí bắt đầu từ 1).
% Ví dụ: ptvtle([2,4,3,1], L) -> L = [2, 3].

ptvtle([], []).
ptvtle([X], [X]).
ptvtle([X, _|T], [X|KQ]) :-
    ptvtle(T, KQ).


% 4.4. hoanvi(L, I, J, KQ): hoán vị hai phần tử ở vị trí I và J (đánh số từ 1) của danh sách L.

lay_pt([H|_], 1, H) :- !.
lay_pt([_|T], I, X) :-
    I > 1,
    I1 is I - 1,
    lay_pt(T, I1, X).

thay_pt([_|T], 1, X, [X|T]) :- !.
thay_pt([H|T], I, X, [H|T1]) :-
    I > 1,
    I1 is I - 1,
    thay_pt(T, I1, X, T1).

hoanvi(L, I, J, KQ) :-
    integer(I), integer(J),
    I >= 1, J >= 1,
    lay_pt(L, I, Xi),
    lay_pt(L, J, Xj),
    thay_pt(L, I, Xj, L1),
    thay_pt(L1, J, Xi, KQ).


% 4.5. tongle(L, S): tính tổng các phần tử lẻ trong danh sách L.

tongle([], 0).
tongle([H|T], S) :-
    integer(H),
    abs(H) mod 2 =:= 1, !,
    tongle(T, S1),
    S is S1 + H.
tongle([_|T], S) :-
    tongle(T, S).


% 4.6. nhohon(L, N, KQ): lấy các phần tử nhỏ hơn giá trị N trong danh sách L.

nhohon([], _, []).
nhohon([H|T], N, [H|KQ]) :-
    number(H), number(N),
    H < N, !,
    nhohon(T, N, KQ).
nhohon([_|T], N, KQ) :-
    nhohon(T, N, KQ).


/*
Ví dụ truy vấn kiểm tra:

4.1. Thêm phần tử vào cuối danh sách:
     thempt([1, 2, 3], 4, L).
     Kết quả: L = [1, 2, 3, 4].

4.2. Nối hai danh sách:
     noids([1, 2], [3, 4, 5], L).
     Kết quả: L = [1, 2, 3, 4, 5].

4.3. Lấy các phần tử ở vị trí lẻ:
     ptvtle([2, 4, 3, 1], L).
     Kết quả: L = [2, 3].

4.4. Hoán vị hai phần tử ở vị trí I và J:
     hoanvi([10, 20, 30, 40], 2, 4, L).
     Kết quả: L = [10, 40, 30, 20].

4.5. Tính tổng các phần tử lẻ:
     tongle([1, 2, 3, 4, 5], S).
     Kết quả: S = 9.

4.6. Lấy các phần tử nhỏ hơn N:
     nhohon([5, 1, 8, 3, 10, 2], 5, L).
     Kết quả: L = [1, 3, 2].
*/
