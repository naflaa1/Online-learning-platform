// Search Form Auto-Submit on Enter
document.addEventListener('DOMContentLoaded', function() {
    const searchInput = document.querySelector('input[name="q"]');
    if (searchInput) {
        searchInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                e.preventDefault();
                this.form.submit();
            }
        });
    }

    // Auto-dismiss alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(function(alert) {
        setTimeout(function() {
            const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
            if (bsAlert) bsAlert.close();
        }, 5000);
    });

    // Confirm before deleting course or review
    deleteBtns = document.querySelectorAll('[data-confirm]');
    deleteBtns.forEach(function(btn) {
        btn.addEventListener('click', function(e) {
            var message = this.getAttribute('data-confirm');
            if (!confirm(message)) {
                e.preventDefault();
            }
        });
    });

    // Enable/disable submit button when quiz is fully answered
    const quizForm = document.querySelector('form[method="post"]');
    if (quizForm && quizForm.querySelector('.question-block')) {
        const radios = quizForm.querySelectorAll('input[type="radio"]');
        radios.forEach(function(radio) {
            radio.addEventListener('change', checkQuizComplete);
        });
        checkQuizComplete();
    }

    // Rating validation (1-5)
    const ratingInput = document.querySelector('input[name="rating"]');
    if (ratingInput) {
        ratingInput.addEventListener('input', function() {
            if (this.value < 1) this.value = 1;
            if (this.value > 5) this.value = 5;
        });
    }
});

function checkQuizComplete() {
    const questions = document.querySelectorAll('.question-block');
    const questionsAnswered = document.querySelectorAll('input[type="radio"]:checked');

    // Check if at least one question is answered per block
    let allAnswered = true;
    questions.forEach(function(q) {
        const questionId = q.querySelector('input[type="radio"]').name;
        const answered = document.querySelector('input[name="' + questionId + '"]:checked');
        if (!answered) {
            allAnswered = false;
        }
    });

    const submitBtn = document.querySelector('button[type="submit"]');
    if (submitBtn) {
        submitBtn.disabled = !allAnswered;
    }
}
