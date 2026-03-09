let score = 0;

function calculateScore() {
    score = 0;
    const answers = document.querySelectorAll('input[type="radio"]:checked');

    answers.forEach(ans => {
        score += parseInt(ans.value);
    });

    document.getElementById("result").innerText =
        "Your Score: " + score + "/15";

    if (score >= 10) {
        document.getElementById("certificateBtn").style.display = "block";
    }
}

function generatePDF() {
    const { jsPDF } = window.jspdf;
    const doc = new jsPDF();

    const name = document.getElementById("username").value;

    doc.text("QUIZ CERTIFICATE", 70, 30);
    doc.text("This is to certify that", 20, 50);
    doc.text(name, 80, 60);
    doc.text("has successfully completed the quiz.", 20, 80);
    doc.text("Score: " + score + "/3", 20, 100);

    doc.save("certificate.pdf");
}