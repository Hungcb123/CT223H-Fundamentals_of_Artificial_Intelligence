like(mary, food).
like(mary, wine).
like(john, wine).
like(john, mary).

like(john, X):-
    like(mary, X).

like(john, X):-
    like(X, wine).

like(john, X):-
    like(X, X).


% --- 1. male(X): X là nam ---
male(james_i).
male(charles_i).
male(charles_ii).
male(james_ii).
male(george_i).

% --- 2. female(X): X là nữ ---
female(catherine).
female(elizabeth).
female(sophia).

parent(james_i, charles_i).
parent(james_i, elizabeth).

parent(charles_i, catherine).
parent(charles_i, charles_ii).
parent(charles_i, james_ii).

parent(elizabeth, sophia).
parent(sophia, george_i).

mother(M, X):-
    parent(M, X),
    male(M).