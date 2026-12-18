const registerForm = document.getElementById("registerForm");

registerForm.addEventListener("submit", function(event) {

    const name = document.getElementById("name").value.trim();
    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value;
    const confirmPassword = document.getElementById("confirmPassword").value;

    if (name === "") {
        event.preventDefault();
        alert("Please enter your name.");
        return;
    }

    if (email === "") {
        event.preventDefault();
        alert("Please enter your email.");
        return;
    }

    if (password.length < 6) {
        event.preventDefault();
        alert("Password must be at least 6 characters.");
        return;
    }

    if (password !== confirmPassword) {
        event.preventDefault();
        alert("Password do not match.");
        return;
    }
});