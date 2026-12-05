% Bài 4.6: Định nghĩa vị từ nhohon(L, N, KQ),
% lấy các phần tử nhỏ hơn một giá trị N nào đó trong một danh sách L.

nhohon([], _, []).
nhohon([H|T], N, [H|KQ]) :-
    number(H), number(N),
    H < N, !,
    nhohon(T, N, KQ).
nhohon([_|T], N, KQ) :-
    nhohon(T, N, KQ).

/*
Ví dụ truy vấn:
?- nhohon([5, 1, 8, 3, 10, 2], 5, L).
L = [1, 3, 2].
*/
