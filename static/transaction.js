const searchInput = 
document.getElementById("searchInput");

searchInput.addEventListener("input" , 
function(){
    const searchValue =
    searchInput.value.toLowerCase();

    const rows =
    document.querySelectorAll("#transactionBody tr");

    rows.forEach(function(row) {
        const text =
        row.textContent.toLowerCase();

        if(text.includes(searchValue)) {
            row.style.display = "";
        } else {
            row.style.display = "none";
        }
    });
});

function deleteTransaction(button) {

    const result = confirm(
        "Are you sure you want to delete this transaction?"
    );

    if (result) {

        const row = button.closest("tr");
        const transactionId = row.getAttribute("data-id");

        console.log("Transaction ID:", transactionId);

        fetch("/delete_transaction/" + transactionId, {
            method: "POST"
        })
        .then(response => {
            if (response.ok) {
                row.remove();
                alert("Transaction deleted!");
            } else {
                alert("Delete failed!");
            }
        })
        .catch(error => {
            console.log(error);
            alert("Something went wrong!");
        });
    }
}