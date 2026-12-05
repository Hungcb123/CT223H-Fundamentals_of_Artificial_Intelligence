% Bài 4.4: Định nghĩa vị từ hoanvi(L, I, J, KQ),
% hoán vị hai phần tử ở vị trí I và J (đánh số từ 1) của 1 danh sách.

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

/*
Ví dụ truy vấn:
?- hoanvi([10, 20, 30, 40], 2, 4, L).
L = [10, 40, 30, 20].

?- hoanvi([1, 2, 3], 1, 3, L).
L = [3, 2, 1].
*/
