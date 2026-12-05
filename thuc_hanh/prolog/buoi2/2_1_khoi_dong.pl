% =====================================================================
% BÀI 2.1: KHỞI ĐỘNG
% =====================================================================

% --- a. Biểu diễn các mệnh đề bằng ngôn ngữ Prolog ---
likes(mary, food).
likes(mary, wine).
likes(john, wine).
likes(john, mary).

% --- c. Bổ sung các luật vào chương trình ---
% 1. John thích những thứ Mary thích:
likes(john, X) :-
    likes(mary, X).

% 2. John thích người thích rượu vang:
likes(john, X) :-
    likes(X, wine).

% 3. John thích những người tự thích chính bản thân họ:
% (Lưu ý: X \= john để tránh đệ quy vô tận khi hỏi likes(john, john))
likes(john, X) :-
    X \= john,
    likes(X, X).

/* ====================================================================
   b. TRUY VẤN VÀ KẾT QUẢ (Khi chưa có câu c / và khi đã có câu c):

   1. Mary có thích thức ăn không?
      | ?- likes(mary, food).
      => yes (true)

   2. John có thích rượu vang không?
      | ?- likes(john, wine).
      => yes (true)

   3. John có thích thức ăn không?
      | ?- likes(john, food).
      => Khi chưa có câu c: no (false)
      => Sau khi bổ sung câu c: yes (true, vì Mary thích food)
   ==================================================================== */
