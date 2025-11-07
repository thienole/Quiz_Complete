let questions = [];
let currentIndex = 0;
let score = 0;
let answersHistory = [];
let shuffleQuestions = true;

// --- DOM elements ---
const startScreen = document.getElementById("start-screen");
const quizScreen = document.getElementById("quiz-screen");
const resultScreen = document.getElementById("result-screen");
const questionNumber = document.getElementById("question-number");
const questionText = document.getElementById("question-text");
const answersContainer = document.querySelector(".answers");
const nextBtn = document.getElementById("next-btn");
const startBtn = document.getElementById("start-btn");
const restartBtn = document.getElementById("restart-btn");
const scoreDisplay = document.getElementById("score");
const reviewBox = document.getElementById("review");
const shuffleToggle = document.getElementById("shuffle-toggle");

// --- Overlay hiệu ứng Đúng/Sai ---
const overlay = document.createElement("div");
overlay.id = "feedback-overlay";
overlay.classList.add("hidden");
document.body.appendChild(overlay);

// --- Event listeners ---
startBtn.addEventListener("click", startQuiz);
restartBtn.addEventListener("click", () => location.reload());
nextBtn.addEventListener("click", nextQuestion);

// --- Bắt đầu bài kiểm tra ---
async function startQuiz() {
  try {
    shuffleQuestions = shuffleToggle ? shuffleToggle.checked : true;
    const res = await fetch(`/api/questions?shuffle=${shuffleQuestions}`);
    questions = await res.json();

    if (!questions || questions.length === 0) {
      alert("Không tìm thấy dữ liệu câu hỏi!");
      return;
    }

    currentIndex = 0;
    score = 0;
    answersHistory = [];

    startScreen.classList.add("hidden");
    quizScreen.classList.remove("hidden");

    showQuestion();
  } catch (error) {
    console.error("Lỗi khi tải câu hỏi:", error);
    alert("Không thể tải dữ liệu câu hỏi!");
  }
}

// --- Hiển thị câu hỏi ---
function showQuestion() {
  resetState();
  const q = questions[currentIndex];
  questionNumber.textContent = `Câu ${currentIndex + 1}/${questions.length}`;
  questionText.innerHTML = q.question;

  answersContainer.innerHTML = "";
  if (q.type === "truefalse") {
    createButton("Đúng", "Đúng", "#26890c");
    createButton("Sai", "Sai", "#e21b3c");
  } else {
    const colors = ["#e21b3c", "#1368ce", "#d89e00", "#26890c"];
    ["A", "B", "C", "D"].forEach((key, i) => {
      if (q.options && q.options[key]) {
        createButton(key, q.options[key], colors[i]);
      }
    });
  }

  if (window.MathJax) MathJax.typesetPromise();
}

// --- Tạo nút đáp án ---
function createButton(key, text, color) {
  const btn = document.createElement("button");
  btn.classList.add("answer");
  btn.style.background = color;
  btn.innerHTML = `<b>${key}.</b> ${text}`;
  btn.onclick = () => selectAnswer(btn, key);
  answersContainer.appendChild(btn);
}

// --- Reset trạng thái ---
function resetState() {
  nextBtn.classList.add("hidden");
  answersContainer.innerHTML = "";
  overlay.classList.add("hidden");
}

// --- Khi chọn đáp án ---
function selectAnswer(button, choice) {
  const q = questions[currentIndex];
  const buttons = document.querySelectorAll(".answer");
  buttons.forEach(b => (b.disabled = true));
  const correct = q.correct?.trim();

  const isCorrect = choice === correct;
  const color = isCorrect ? "rgba(0,255,0,0.5)" : "rgba(255,0,0,0.5)";
  const message = isCorrect ? "✅ Đúng rồi!" : "❌ Sai!";

  overlay.style.background = color;
  overlay.textContent = message;
  overlay.classList.remove("hidden");

  if (isCorrect) {
    button.classList.add("correct");
    score++;
  } else {
    button.classList.add("wrong");
    buttons.forEach(b => {
      if (b.innerHTML.startsWith(`<b>${correct}`)) {
        b.classList.add("correct");
        b.insertAdjacentHTML("beforeend", " ✅");
      } else if (b === button) {
        b.insertAdjacentHTML("beforeend", " ❌");
      }
    });
  }

  answersHistory.push({ q: q.question, your: choice, correct, result: isCorrect });

  setTimeout(() => {
    overlay.classList.add("hidden");
    nextBtn.classList.remove("hidden");
  }, 2000);

  if (window.MathJax) MathJax.typesetPromise();
}

// --- Câu tiếp theo ---
function nextQuestion() {
  currentIndex++;
  if (currentIndex < questions.length) {
    showQuestion();
  } else {
    showResults();
  }
}

// --- Hiển thị kết quả ---
function showResults() {
  quizScreen.classList.add("hidden");
  resultScreen.classList.remove("hidden");

  const total = questions.length;
  const finalScore = (score / total) * 10;
  scoreDisplay.textContent = `Điểm của bạn: ${finalScore.toFixed(2)} / 10 (${score}/${total} câu đúng)`;

  reviewBox.innerHTML = "";
  answersHistory.forEach((ans, i) => {
    const p = document.createElement("p");
    p.innerHTML = `
      <strong>Câu ${i + 1}:</strong> ${ans.q}<br>
      ➤ Bạn chọn: <b>${ans.your}</b> | Đáp án đúng: <b>${ans.correct}</b> | 
      ${ans.result ? "✅ Đúng" : "❌ Sai"}<br><br>
    `;
    reviewBox.appendChild(p);
  });

  if (window.MathJax) MathJax.typesetPromise();
}
