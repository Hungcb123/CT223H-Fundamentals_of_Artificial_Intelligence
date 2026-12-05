% Bài 4.1: Định nghĩa vị từ thempt(L1, X, L2),
% thực hiện thêm phần tử X vào cuối danh sách L1 tạo thành danh sách L2.

thempt([], X, [X]).
thempt([H|T], X, [H|T1]) :-
    thempt(T, X, T1).

/*
?- thempt([1, 2, 3], 4, L).
L = [1, 2, 3, 4].

?- thempt([], 5, L).
L = [5].
*/
