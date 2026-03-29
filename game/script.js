// Mendapatkan elemen dari HTML
const userScoreSpan = document.getElementById('user-score');
const compScoreSpan = document.getElementById('comp-score');
const resultDiv = document.getElementById('result');
const choices = document.querySelectorAll('.choice');
const resetBtn = document.getElementById('reset-btn');

// Variabel untuk menyimpan skor
let userScore = 0;
let compScore = 0;

// Fungsi untuk mendapatkan pilihan komputer secara acak
function getComputerChoice() {
    const choicesArr = ['rock', 'paper', 'scissors'];
    // Math.random menghasilkan angka antara 0 (inklusif) dan 1 (eksklusif)
    const randomIndex = Math.floor(Math.random() * 3);
    return choicesArr[randomIndex];
}

// Fungsi untuk mengkonversi ID ke Emoji/Nama yang lebih bagus
function convertToWord(choice) {
    if (choice === 'rock') return '✊ Batu';
    if (choice === 'paper') return '✋ Kertas';
    return '✌️ Gunting';
}

// Fungsi utama untuk menjalankan permainan
function game(userChoice) {
    const computerChoice = getComputerChoice();
    const userDisplay = convertToWord(userChoice);
    const compDisplay = convertToWord(computerChoice);
    let message = '';
    let resultClass = '';

    // Logika permainan
    switch (userChoice + computerChoice) {
        // Kasus Menang
        case 'rockscissors':
        case 'paperrock':
        case 'scissorspaper':
            userScore++;
            message = `${userDisplay} mengalahkan ${compDisplay}. Anda MENANG! 🎉`;
            resultClass = 'win';
            break;
        
        // Kasus Kalah
        case 'rockpaper':
        case 'paperscissors':
        case 'scissorsrock':
            compScore++;
            message = `${compDisplay} mengalahkan ${userDisplay}. Anda KALAH. 😢`;
            resultClass = 'lose';
            break;

        // Kasus Seri (Draw)
        case 'rockrock':
        case 'paperpaper':
        case 'scissorsscissors':
            message = `${userDisplay} vs ${compDisplay}. Hasilnya SERI. 🤝`;
            resultClass = 'draw';
            break;
    }

    // Memperbarui skor dan hasil di tampilan
    userScoreSpan.textContent = `Anda: ${userScore}`;
    compScoreSpan.textContent = `Komputer: ${compScore}`;
    resultDiv.innerHTML = message;

    // Menghapus kelas hasil sebelumnya dan menambahkan yang baru
    resultDiv.classList.remove('win', 'lose', 'draw');
    // Tambahkan delay kecil agar animasi perubahan warna terlihat (opsional)
    setTimeout(() => resultDiv.classList.add(resultClass), 10);
}

// Menambahkan Event Listener untuk setiap tombol pilihan
choices.forEach(choice => {
    choice.addEventListener('click', function() {
        game(this.id);
    });
});

// Menambahkan Event Listener untuk tombol Reset
resetBtn.addEventListener('click', () => {
    userScore = 0;
    compScore = 0;
    userScoreSpan.textContent = `Anda: ${userScore}`;
    compScoreSpan.textContent = `Komputer: ${compScore}`;
    resultDiv.innerHTML = 'Pilih gerakan Anda!';
    resultDiv.classList.remove('win', 'lose', 'draw');
});