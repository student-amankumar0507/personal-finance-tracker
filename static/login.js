const loginForm = document.getElementById("loginForm");

loginForm.addEventListener("submit", function(event) {

    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value;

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

});