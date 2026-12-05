% Bài 4.5: Định nghĩa vị từ tongle(L, S),
% tính tổng các phần tử lẻ trong danh sách L.

tongle([], 0).
tongle([H|T], S) :-
    integer(H),
    abs(H) mod 2 =:= 1, !,
    tongle(T, S1),
    S is S1 + H.
tongle([_|T], S) :-
    tongle(T, S).

/*
Ví dụ truy vấn:
?- tongle([1, 2, 3, 4, 5], S).
S = 9.

?- tongle([-3, 2, 5], S).
S = 2.
*/
