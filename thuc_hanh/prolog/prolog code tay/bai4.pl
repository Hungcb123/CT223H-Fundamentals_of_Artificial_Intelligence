thempt([], X, [X]).
thempt([H|T], X, [H|T1]) :-
    thempt(T, X, T1).


noids([], L2, L2).
noids([H|T], L2, [H|TR]):-
    noids(T, L2, TR).


ptvtle([], []).
ptvtle([X], [X]).
ptvtle([H1, _ |T], [H1|T1]):-
    ptvtle(T, T1).

laypt([H|T], 1, H).
laypt([H|T], I, X):-
    I1 is I -1,
    laypt(T, I1, X).


thaypt([H|T], 1, X, [X|T]).
thaypt([H|T], I, X, [H|T1]):-
    I1 is I - 1,
    thaypt(T, I1, X, T1).

hoanvi(L, I, J, LR):-
    laypt(L, I, X),
    laypt(L, J, Y),
    thaypt(L, I, Y, L1),
    thaypt(L1, J, X, LR).

tongle([X], X).
tongle([H, _ |T], S):-
    tongle(T, S1),
    S is S1 + H.

nhohon([], N, []).
nhohon([H|T], N, [H|T1]):-
    H < N, !,
    nhohon(T, N, T1).
nhohon([_|T], N, T1):-
    nhohon(T, N, T1).
