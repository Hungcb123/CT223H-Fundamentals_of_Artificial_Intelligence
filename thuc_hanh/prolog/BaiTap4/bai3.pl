% Bài 4.3: Định nghĩa vị từ ptvtle(L, KQ),
% lấy các phần tử ở vị trí lẻ của 1 danh sách (vị trí bắt đầu từ 1).
% Ví dụ: ptvtle([2,4,3,1], L), L = [2, 3].

ptvtle([], []).
ptvtle([X], [X]).
ptvtle([X, _|T], [X|KQ]) :-
    ptvtle(T, KQ).

/*
Ví dụ truy vấn:
?- ptvtle([2, 4, 3, 1], L).
L = [2, 3].

?- ptvtle([10, 20, 30], L).
L = [10, 30].
*/
