const incomeForm = 
document.getElementById("incomeForm");

incomeForm.addEventListener("submit" , 
function(event){

    const amount =
    document.getElementById("amount");

    const category =
    document.getElementById("category").value.trim();

    const date =
    document.getElementById("date").value;

    const numberInputs =
    document.querySelectorAll('input[type="number"]');
    numberInputs.forEach(function(input){

        input.addEventListener("input",
            function() {
                if (Number(input.value) < 0) {
                    input.value = "";
                }
            });
    });

    if (amount === "" || Number(amount) <= 0) {
        alert("please enter a valid amount.")
        event.preventDefault();
        return;
    }

    if (category === "") {
        alert("please enter income category.");
        event.preventDefault();;
        return;
    }

    if (date === "") {
        alert("please select a date.");
        event.preventDefault();
        return;
    }
    alert("Income Successful")

      });

      console.log(
        "Personal Finance Tracker javaScript loaded successfully!"
      );