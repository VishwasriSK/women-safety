document.addEventListener("DOMContentLoaded", function () {
    const userId = localStorage.getItem("user_id");
    const authToken = localStorage.getItem("authToken");

    const sosButtons = document.querySelectorAll("#sosButton, .sos");

    function sendSOSAlert() {
        if (!userId || !authToken) {
            alert("⚠️ Please login to use the SOS feature.");
            return;
        }

        alert("🚨 Sending SOS Alert...");

        fetch(`http://127.0.0.1:8000/api/sos/${userId}`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "Authorization": `Bearer ${authToken}`
            },
            body: JSON.stringify({ message: "User pressed SOS" }) // Optional message
        })
        .then(response => response.json())
        .then(data => {
            if (data.message) {
                alert("✅ SOS Alert Sent Successfully!\n" + (data.alerts?.join('\n') || ""));
            } else {
                alert("⚠️ Failed to send SOS alert. Try again!");
            }
        })
        .catch(error => {
            console.error("Error:", error);
            alert("❌ Error: Unable to send SOS alert.");
        });
    }

    sosButtons.forEach(button => {
        button.addEventListener("click", sendSOSAlert);
    });
});
