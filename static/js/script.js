// script.js

// Confirm before submitting complaint
document.addEventListener("DOMContentLoaded", function() {
    const complaintForm = document.querySelector("form");

    if (complaintForm) {
        complaintForm.addEventListener("submit", function(e) {
            const title = document.querySelector('input[name="title"]').value.trim();
            const description = document.querySelector('textarea[name="description"]').value.trim();

            if (title === "" || description === "") {
                e.preventDefault();
                alert("Please fill in both Title and Description before submitting.");
                return false;
            }

            if (!confirm("Are you sure you want to submit this complaint?")) {
                e.preventDefault();
                return false;
            }
        });
    }

    // Optional: Highlight status colors in complaint_status.html
    const statusCells = document.querySelectorAll("td:nth-child(4)");
    statusCells.forEach(cell => {
        const status = cell.textContent.trim();
        if (status === "Pending") {
            cell.style.color = "red";
            cell.style.fontWeight = "bold";
        } else if (status === "In Progress") {
            cell.style.color = "orange";
            cell.style.fontWeight = "bold";
        } else if (status === "Resolved") {
            cell.style.color = "green";
            cell.style.fontWeight = "bold";
        }
    });
});