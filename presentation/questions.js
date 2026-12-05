"use strict";

const routeQuestions = [
  ["Problem 1 · Grid City", [
    { id: "1a", title: "Chi phí và đường đi tối ưu", run: "grid",
      prompt: "Trên lưới vô hạn, mỗi bước từ (x, y) có chi phí 1 + max(x, 0). Từ (0, 0) đến (m, n) với m, n ≥ 0, chi phí nhỏ nhất là bao nhiêu? Hãy mô tả đường đi và xét tính duy nhất.",
      answers: ["C* = n + m(m + 1)/2. Đi n bước về bắc ở cột x = 0, rồi m bước về đông.",
        "Các bước về đông bắt buộc tốn lần lượt 1, 2, …, m. Di chuyển dọc tại x > 0 tăng chi phí, còn đi vòng thêm bước có chi phí dương. Vì vậy thứ tự tối ưu là duy nhất, kể cả khi một tọa độ đích bằng 0."] },
    { id: "1b", title: "Ba nhận định về UCS trên lưới", run: "grid",
      prompt: "Đúng hay sai? (i) Lưới vô hạn khiến UCS không dừng. (ii) UCS tìm đường tối ưu và chỉ duyệt trong hình chữ nhật nối đầu và đích. (iii) UCS chỉ mở rộng trạng thái có chi phí đã đi không lớn hơn chi phí tối ưu tới đích.",
      answers: ["(i) Sai. Phân nhánh hữu hạn và chi phí mỗi bước ≥ 1 nên chỉ có hữu hạn trạng thái được mở rộng trước khi gặp đích hữu hạn.",
        "(ii) Sai. UCS ưu tiên theo chi phí đã đi và có thể xét cả các nút ngoài hình chữ nhật.",
        "(iii) Đúng. Khi đích được lấy khỏi hàng đợi ưu tiên, chi phí của các trạng thái đã lấy không lớn hơn chi phí tới đích."] },
    { id: "1c", title: "Thay đổi chi phí trên đồ thị tổng quát", run: "weighted",
      prompt: "Đúng hay sai? (i) Thêm một cạnh không làm tăng chi phí tối ưu. (ii) Hạ chi phí một cạnh đủ thấp buộc UCS dùng nó khi tồn tại đường tới đích. (iii) Cộng 1 vào mọi cạnh giữ nguyên đường tối ưu.",
      answers: ["(i) Đúng vì các đường đi cũ vẫn khả dụng.",
        "(ii) Sai vì cạnh có thể dẫn vào ngõ cụt. Cạnh âm cũng vi phạm điều kiện áp dụng UCS thông thường.",
        "(iii) Sai. Đường hai cạnh 1 + 1 ban đầu thắng cạnh trực tiếp 2,5. Sau khi tăng mọi cạnh thêm 1, hai chi phí lần lượt là 4 và 3,5."] },
  ]],
  ["Problem 2 · Tìm đường theo tag", [
    { id: "2a", title: "Cài đặt ShortestPathProblem", run: "campus",
      prompt: "Cài đặt startState, isEnd và actionSuccessorsAndCosts để tìm tuyến chi phí nhỏ nhất từ startLocation đến bất kỳ nút nào có endTag.",
      answers: ["Trạng thái chứa location. Bắt đầu ở startLocation và kết thúc khi nút hiện tại có endTag. Mỗi cạnh kề trả về ID nút kế tiếp, trạng thái mới và độ dài cạnh. UCS lấy nút đích khả dụng có chi phí nhỏ nhất."] },
    { id: "2b", title: "Hai tuyến tùy chỉnh theo tag đích", run: "food",
      prompt: "Chọn hai cặp điểm xuất phát và tag đích để minh họa. Với một cặp, nêu điều hữu ích rút ra từ tuyến đường. Với cặp còn lại, giải thích vì sao tuyến tối ưu theo mô hình chưa phù hợp với nhu cầu thực tế.",
      answers: ["Từ Gates với tag amenity=food, tuyến tới Cantor Arts Center dài khoảng 659,15 m. Tag giúp tìm một địa điểm phù hợp mà không cần biết trước tên đích.",
        "Từ Rains với cùng tag, tuyến tới Coupa tại Green Library dài khoảng 1.255,80 m. Nếu mục tiêu thật là gặp bạn ở Tresidder, tag đồ ăn chung thiếu ràng buộc về địa điểm hẹn."] },
    { id: "2c", title: "Ngoại tác khi nhiều người dùng định tuyến",
      prompt: "Nêu một tác động tiêu cực với người dùng, một tác động với người không dùng hệ thống và cách giảm chênh lệch giữa mô hình tìm đường với thực tế.",
      answers: ["Việc dồn nhiều người vào lối hẹp có thể làm người dùng mất nhiều thời gian hơn. Người đi bộ hoặc đi xe đạp tại chỗ cũng có thể gặp lối đi đông và nguy cơ va chạm cao hơn. Đưa sức chứa và mức độ đông vào chi phí, phân bổ sang nhiều tuyến phù hợp và hạn chế gợi ý qua khu vực cần yên tĩnh."] },
  ]],
  ["Problem 3 · Waypoint không theo thứ tự", [
    { id: "3a", title: "Cài đặt WaypointsShortestPathProblem", run: "campus-waypoints",
      prompt: "Thiết kế trạng thái gọn cho đường ngắn nhất đi qua mọi tag waypoint theo thứ tự bất kỳ. Một nút có thể thỏa nhiều tag và điểm xuất phát cũng được tính.",
      answers: ["Trạng thái trong mã hiện tại là (vị trí, tuple tag còn thiếu). Loại tag tại điểm xuất phát và sau mỗi bước chuyển. Cho phép kết thúc khi nút có tag đích và tuple đã rỗng.",
        "Hai lần tới cùng một vị trí có thể là hai trạng thái khác nhau nếu các tag còn thiếu khác nhau."] },
    { id: "3b", title: "Cận trên số trạng thái",
      prompt: "Với n vị trí và k waypoint tag khác nhau, UCS có thể gặp tối đa bao nhiêu trạng thái theo cách biểu diễn ở 3a?",
      answers: ["Cận trên là n × 2ᵏ. Có n lựa chọn vị trí và 2ᵏ tập con của các tag còn thiếu. Số trạng thái thật sự đến được tùy thuộc đồ thị và cách các tag phân bố."] },
    { id: "3c", title: "Tuyến tùy chỉnh ghé ít nhất hai điểm", run: "report-waypoints",
      prompt: "Chọn điểm đi, tag đích và ít nhất hai waypoint tag. Chạy tìm đường, trực quan hóa thứ tự ghé và nêu điều rút ra từ kết quả.",
      answers: ["Trong PDF, tuyến Gates → Coupa tại Green Library → Bookstore → Rains thỏa amenity=food và landmark=bookstore, dài khoảng 2.256,33 m. Dù khai báo hiệu sách trước, thuật toán có thể ghé quán ăn trước để giảm tổng quãng đường.",
        "Web cũng có cấu hình hiện tại của mã nguồn, ghé The Oval và Memorial Church trước khi đến Hoover Tower. Chọn từng cấu hình để so sánh."] },
    { id: "3d", title: "Waypoint cho tài xế và quyền riêng tư",
      prompt: "Giữa hai cuốc xe, hãy đề xuất waypoint hỗ trợ tài xế, thông tin cần có để chọn điểm phù hợp và rủi ro nếu công ty lạm dụng tính năng hoặc thu thập quá nhiều dữ liệu.",
      answers: ["Có thể gợi ý điểm nghỉ, nhà vệ sinh hoặc chỗ ăn uống và chừa đủ thời gian dừng. Nhu cầu hỗ trợ vận động do tài xế tự nguyện cung cấp giúp chọn điểm dễ tiếp cận.",
        "Ép tài xế ghé đối tác thương mại có thể làm tăng quãng đường và giảm thời gian nghỉ. Chỉ thu thông tin cần thiết và cho tài xế quyền quyết định dùng thông tin đó."] },
  ]],
  ["Problem 4 · Tăng tốc với A*", [
    { id: "4a", title: "Chuyển A* thành UCS", run: "reduction",
      prompt: "Cài aStarReduction để UCS trên bài toán biến đổi có thứ tự ưu tiên như A*. Các trạng thái, hành động và điều kiện đích giữ nguyên.",
      answers: ["Đặt c′(s, s′) = c(s, s′) + h(s′) − h(s). Khi cộng trên cả đường đi, ta được g′(s) = g(s) + h(s) − h(start). Vì h(start) cố định, thứ tự ưu tiên giống A*.",
        "Heuristic nhất quán cho c′ ≥ 0. Nếu h bằng 0 tại mọi đích, thứ tự theo chi phí gốc của các đường hoàn chỉnh được bảo toàn."] },
    { id: "4b", title: "StraightLineHeuristic", run: "straight",
      prompt: "Cài heuristic khoảng cách đường chim bay tới đích gần nhất trong số mọi nút có endTag. Có thể tiền xử lý dữ liệu gì?",
      answers: ["Lưu trước tọa độ các nút có tag đích, rồi dùng computeDistance và lấy min ở mỗi trạng thái. Khi độ dài cạnh phù hợp với khoảng cách địa lý, h là cận dưới của chi phí còn lại.",
        "Mã đang chạy trả 0 khi không có tọa độ đích. Báo cáo PDF mô tả quy ước +∞ cho trường hợp đó."] },
    { id: "4c", title: "NoWaypointsHeuristic", run: "nowaypoints",
      prompt: "Tính khoảng cách ngắn nhất tới tag đích khi bỏ các waypoint. Tiền xử lý thế nào để mỗi lần đánh giá chỉ cần tra bảng?",
      answers: ["Nối nút giả END tới mọi đích với chi phí 0 và chạy UCS ngược một lần. Đường hai chiều có cùng chi phí, nên dist(END, v) là khoảng cách tốt nhất từ v đến một đích khi bỏ qua waypoint.",
        "Tra bảng theo vị trí. Mã đang chạy dùng 0 khi vị trí không có trong bảng, còn PDF mô tả +∞. Điều kiện ghé đủ tag vẫn được kiểm tra bởi bài toán gốc."] },
  ]],
];

const logicCode = (id, title, prompt, answer, testCount) => ({
  id, title, prompt, answers: answer ? [answer] : [], run: "logic", testCount,
});
const logicWritten = (id, title, prompt, ...answers) => ({ id, title, prompt, answers });
const liarFacts = [
  ["Lời khai của Mark", "Mark nói mình không làm sập máy chủ.", "TellTruth(mark) ↔ ¬CrashedServer(mark)."],
  ["Lời khai của John", "John quy trách nhiệm cho Nicole.", "TellTruth(john) ↔ CrashedServer(nicole)."],
  ["Lời khai của Nicole", "Nicole phủ nhận mình làm và quy trách nhiệm cho Susan.", "TellTruth(nicole) ↔ (¬CrashedServer(nicole) ∧ CrashedServer(susan))."],
  ["Lời khai của Susan", "Susan nói Nicole nói dối.", "TellTruth(susan) ↔ ¬TellTruth(nicole)."],
  ["Một người nói thật", "Mã hóa điều kiện chỉ có đúng một người nói thật.", "Tồn tại một người nói thật, và mọi người nói thật đều trùng với người đó."],
  ["Một người làm sập máy chủ", "Mã hóa điều kiện chỉ có đúng một người làm sập máy chủ.", "Tồn tại một thủ phạm, và mọi người làm sập máy chủ đều trùng với người đó."],
];
const integerFacts = [
  ["Số kế tiếp duy nhất", "Mỗi số có đúng một số kế tiếp khác nó.", "Dùng ∀x ∃y, thêm điều kiện y ≠ x và ràng buộc mọi số kế tiếp của x đều bằng y."],
  ["Chẵn hoặc lẻ", "Mỗi số thuộc đúng một trong hai loại chẵn và lẻ.", "Dùng hoặc loại trừ giữa Odd(x) và Even(x)."],
  ["Số kế tiếp của số chẵn", "Số kế tiếp của số chẵn là số lẻ.", "Even(x) ∧ Successor(x, y) ⇒ Odd(y)."],
  ["Số kế tiếp của số lẻ", "Số kế tiếp của số lẻ là số chẵn.", "Odd(x) ∧ Successor(x, y) ⇒ Even(y)."],
  ["Số kế tiếp lớn hơn", "Số kế tiếp của mỗi số lớn hơn chính số đó.", "Successor(x, y) ⇒ Larger(y, x)."],
  ["Tính bắc cầu của Larger", "Nếu x lớn hơn y và y lớn hơn z, suy ra x lớn hơn z.", "Larger(x, y) ∧ Larger(y, z) ⇒ Larger(x, z)."],
];

const logicQuestions = [
  ["Problem 1 · Logic mệnh đề", [
    logicCode("1a", "Mùa hè ở California", "Biểu diễn câu điều kiện: vào mùa hè, nếu đang ở California thì trời không mưa.", "(Summer ∧ California) ⇒ ¬Rain."),
    logicCode("1b", "Mưa, vòi tưới và mặt đất ướt", "Biểu diễn câu: mặt đất ướt khi và chỉ khi có mưa hoặc vòi tưới đang bật.", "Wet ⇔ (Rain ∨ Sprinklers). Hai vế phải có cùng giá trị chân lý."),
    logicCode("1c", "Ngày hoặc đêm", "Biểu diễn điều kiện chỉ một trong hai mệnh đề ngày và đêm đúng.", "(Day ∨ Night) ∧ ¬(Day ∧ Night)."),
  ]],
  ["Problem 2 · Logic vị từ bậc nhất", [
    logicCode("2a", "Mỗi người đều có cha hoặc mẹ", "Dùng Person và Parent để nói mọi người có ít nhất một phụ huynh. Đề chỉ yêu cầu điều kiện Person cho đối tượng được xét.", "∀x [Person(x) ⇒ ∃y Parent(x, y)]."),
    logicCode("2b", "Có người không có con", "Viết công thức phát biểu tồn tại ít nhất một người không có con.", "∃x [Person(x) ∧ ¬∃y Child(x, y)]."),
    logicCode("2c", "Định nghĩa quan hệ Father", "Định nghĩa Father(x, y) bằng quan hệ Parent và thuộc tính Male. Theo quy ước trong mã, y là phụ huynh của x.", "∀x ∀y [Father(x, y) ⇔ (Male(y) ∧ Parent(x, y))]."),
    logicCode("2d", "Định nghĩa quan hệ Granddaughter", "Định nghĩa Granddaughter(x, y) bằng Female và hai bước quan hệ Child. Theo quy ước trong mã, y là cháu gái của x.", "∀x ∀y [Granddaughter(x, y) ⇔ (Female(y) ∧ ∃z (Child(x, z) ∧ Child(z, y)))]."),
  ]],
  ["Problem 3 · Liar Puzzle", [
    logicCode("3a", "Cài đặt liar()", "Trả về sáu công thức theo thứ tự lời khai và ràng buộc, cùng truy vấn xác định ai làm sập máy chủ.", "Bốn công thức đầu nối tính trung thực với nội dung lời khai bằng tương đương logic. Hai công thức sau áp ràng buộc duy nhất."),
    ...liarFacts.map(([title, prompt, answer], i) => logicCode(`3a-${i}`, title, prompt, answer)),
    logicCode("3a-all", "Kiểm tra đồng thời sáu công thức", "Lấy hội của toàn bộ lời khai và ràng buộc rồi đối chiếu các mô hình thỏa với grader."),
    logicCode("3a-run", "Truy vấn ai làm sập máy chủ", "Đưa sáu điều kiện vào cơ sở tri thức rồi hỏi CrashedServer($x). Xác định thêm người nói thật từ cùng cơ sở tri thức.", "Mark làm sập máy chủ. Susan là người duy nhất nói thật, vì lời phủ nhận của Mark, lời buộc tội của John và hai ý trong lời khai của Nicole đều không thỏa."),
  ]],
  ["Problem 4 · Số chẵn và số lẻ", [
    logicCode("4a", "Cài đặt ints()", "Biểu diễn sáu tiên đề về số kế tiếp, chẵn/lẻ và quan hệ Larger. Truy vấn hỏi liệu mỗi số có một số chẵn lớn hơn nó hay không.", "Nếu x lẻ, số kế tiếp của x chẵn và lớn hơn x. Nếu x chẵn, đi hai bước và dùng tính bắc cầu để tìm số chẵn lớn hơn."),
    ...integerFacts.map(([title, prompt, answer], i) => logicCode(`4a-${i}`, title, prompt, answer)),
    logicCode("4a-all", "Kiểm tra hội của sáu tiên đề", "Dùng grader kiểm tra đồng thời các công thức thay vì từng công thức đứng riêng."),
    logicCode("4a-run", "Truy vấn hệ quả về số chẵn", "Nạp các tiên đề và chạy model checking của grader trên miền hữu hạn của bài kiểm thử.", "Kết quả Yes. Trường hợp x lẻ cần một bước kế tiếp. Trường hợp x chẵn cần hai bước và tính bắc cầu."),
  ]],
  ["Problem 5 · Phân tích ngữ nghĩa · Điểm thưởng", [
    logicCode("5a", "Mỗi người thích một con mèo nào đó", "Viết createRule1 cho mẫu every $Noun $Verb some $Noun, rồi xem parser tạo công thức và truy vấn hệ quả.", "Lượng từ ∀ đặt ngoài ∃, nên mỗi người có thể thích một con mèo khác nhau.", 5),
    logicCode("5b", "Có một con mèo được mọi người thích", "Viết createRule2 cho mẫu there is some $Noun that every $Noun $Verb.", "Lượng từ ∃ đặt ngoài ∀. Phải có cùng một con mèo được mọi người thích.", 3),
    logicCode("5c", "Giải tham chiếu the former và the latter", "Viết createRule3 cho một câu điều kiện với hai đối tượng. Trong vế kết luận, the former chỉ chủ thể thứ nhất và the latter chỉ đối tượng thứ hai.", "Nếu x là người, y là mèo và x thích y, suy ra x cho y ăn. Với hai đối tượng Jon và Garfield, cơ sở tri thức suy ra Feeds(jon, garfield).", 4),
  ]],
  ["Problem 6 · Khả năng giải thích", [
    logicWritten("6a", "Hệ thống logic có thể giải thích điều gì?", "Ngoài đáp án, hệ thống logic bậc nhất có thể đưa ra thông tin gì giúp người đọc hiểu kết luận?", "Có thể đưa ra chuỗi suy diễn hoặc chứng minh và chỉ rõ dữ kiện, giả định và quy tắc được dùng. Người đọc dựa vào đó để kiểm tra từng bước."),
    logicWritten("6b", "Khi nào chuỗi suy luận chưa đủ?", "Giải thích vì sao một chứng minh hợp lệ vẫn có thể chưa biện minh được cho quyết định ngoài thực tế.", "Chứng minh đúng với các tiền đề đã nhập. Dữ kiện sai, thiếu hoặc giả định thủ phạm bắt buộc nằm trong bốn người đều có thể làm kết luận lệch thực tế."),
    logicWritten("6c", "Bốn lợi ích của khả năng giải thích", "Đánh giá lời giải thích theo bốn khía cạnh: tôn trọng người bị ảnh hưởng, kiểm tra tính công bằng, phản biện và sửa quyết định, hỗ trợ thay đổi hành vi.", "Giải thích dễ đọc cho người bị ảnh hưởng biết căn cứ của quyết định. Công khai dữ kiện và quy tắc giúp kiểm tra công bằng và chỉ ra điểm cần sửa. Việc thay đổi hành vi chỉ hữu ích khi hệ thống nêu đúng yếu tố mà người dùng có thể điều chỉnh."),
  ]],
  ["Problem 7 · Soundness và completeness", [
    logicWritten("7a", "GPT-3.5 có sound và complete không?", "Nếu xem đầu ra của GPT-3.5 là kết quả suy diễn, hãy xét soundness và completeness theo các định nghĩa logic. Nêu ví dụ cho mỗi tính chất.", "GPT-3.5 có thể tạo trích dẫn bịa đặt hoặc phát biểu sai, nên không bảo đảm soundness. Mô hình cũng có thể bỏ sót một kết luận có chứng minh hợp lệ từ tiền đề, nên không bảo đảm completeness."),
    logicWritten("7b", "Chọn hệ thống cho tình huống an toàn trọng yếu", "Hệ A sound nhưng chưa complete, hệ B complete nhưng thiếu soundness. Chọn hệ nào nếu hành động dựa trên một kết luận sai có hậu quả nghiêm trọng?", "Chọn A. Mọi kết luận A suy ra đều là hệ quả của cơ sở tri thức. A có thể bỏ sót kết luận đúng, nhưng hạn chế việc hành động theo một suy diễn sai."),
    logicWritten("7c", "Chọn hệ thống khi có bộ xác minh riêng", "Với hai hệ ở 7b và một bộ xác minh độc lập, chọn hệ nào nếu mục tiêu là thu được nhiều hệ quả đúng nhất?", "Chọn B để sinh đủ các hệ quả đúng. Bộ xác minh đáng tin cậy cần lọc các kết luận sai trước khi sử dụng chúng."),
  ]],
];
