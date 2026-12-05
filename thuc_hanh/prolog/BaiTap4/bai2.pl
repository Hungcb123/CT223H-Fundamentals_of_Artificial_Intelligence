% Bài 4.2: Định nghĩa vị từ noids(L1, L2, L3),
% nối hai danh sách L1 và L2 tạo thành danh sách L3.

noids([], L2, L2).
noids([H|T], L2, [H|T3]) :-
    noids(T, L2, T3).

/*
Ví dụ truy vấn:
?- noids([1, 2], [3, 4, 5], L).
L = [1, 2, 3, 4, 5].

?- noids([], [3, 4], L).
L = [3, 4].
*/
