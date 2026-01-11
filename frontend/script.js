document.addEventListener("DOMContentLoaded", function () {
    const authToken = localStorage.getItem("authToken");
    const userId = localStorage.getItem("user_id");

    if (!authToken || !userId) {
        if (window.location.pathname !== "/login.html") {
            window.location.href = "login.html";
        }
    }

    if (window.location.pathname === "/emergency_contact.html" && (!authToken || !userId)) {
        alert("You must log in first!");
        window.location.href = "login.html";
    }
});

//  LOGIN FUNCTION
document.getElementById("loginForm")?.addEventListener("submit", async function (event) {
    event.preventDefault();

    const email = document.getElementById("email").value;
    const password = document.getElementById("password").value;

    // Basic validation
    if (!email || !password) {
        alert("Please provide both email and password.");
        return;
    }

    try {
        let response = await fetch("http://127.0.0.1:8000/api/login/", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ email, password })
        });

        let result = await response.json();
        if (response.ok) {
            localStorage.setItem("authToken", result.access_token);
            localStorage.setItem("user_email", email);
            localStorage.setItem("user_id", result.id); // ✅ store user_id for SOS
            window.location.href = "emergency_contact.html";
        } else {
            alert(result.detail || "Invalid credentials!");
        }
    } catch (error) {
        alert("An error occurred: " + error.message);
    }
});

//  REGISTER FUNCTION
async function registerUser() {
    const email = document.getElementById("email").value;
    const password = document.getElementById("password").value;

    if (!email || !password) {
        alert("Please provide both email and password.");
        return;
    }

    try {
        let response = await fetch("http://127.0.0.1:8000/api/register/", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ email, password })
        });

        let result = await response.json();
        if (response.ok) {
            alert("Registration successful! Redirecting...");
            window.location.href = "login.html"; // Redirect to login page after registration
        } else {
            document.getElementById("message").innerHTML = 
                `<p style="color: red;">Error: ${result.detail || "Registration Failed"}</p>`;
        }
    } catch (error) {
        console.error("Registration error:", error);
    }
}

//  SEND SOS FUNCTION (Updated to RESTful format)
async function sendSOS() {
    const userId = localStorage.getItem("user_id");
    const authToken = localStorage.getItem("authToken");

    if (!userId || !authToken) {
        alert("Please log in first!");
        return;
    }

    try {
        let response = await fetch(`http://127.0.0.1:8000/api/sos/${userId}`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "Authorization": `Bearer ${authToken}`
            },
            body: JSON.stringify({ message: "SOS triggered!" }) // Optional payload
        });

        let result = await response.json();
        if (response.ok) {
            alert(result.message || "SOS sent successfully!");
        } else {
            alert(result.detail || "Failed to send SOS alert!");
        }
    } catch (error) {
        console.error("Error sending SOS:", error);
    }
}

//  LOGOUT FUNCTION
function logoutUser() {
    localStorage.removeItem("authToken");
    localStorage.removeItem("user_email");
    localStorage.removeItem("user_id");
    window.location.href = "login.html";
}

// ADD EMERGENCY CONTACT FUNCTION
async function addEmergencyContact() {
    const userId = localStorage.getItem("user_id");
    const name = document.getElementById("contactName").value;
    const phone = document.getElementById("contactPhone").value;

    if (!userId || !name || !phone) {
        alert("Please provide a name and phone number for the emergency contact.");
        return;
    }

    try {
        let response = await fetch("http://127.0.0.1:8000/api/emergency-contacts/", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "Authorization": `Bearer ${localStorage.getItem("authToken")}`
            },
            body: JSON.stringify({
                user_id: userId,
                name: name,
                phone: phone
            })
        });

        let result = await response.json();
        if (response.ok) {
            alert("Emergency contact added successfully!");
        } else {
            alert(result.detail || "Failed to add emergency contact!");
        }
    } catch (error) {
        console.error("Error adding emergency contact:", error);
    }
}

//  GET EMERGENCY CONTACTS FUNCTION
async function getEmergencyContacts() {
    const userId = localStorage.getItem("user_id");

    if (!userId) {
        alert("Please log in first!");
        return;
    }

    try {
        let response = await fetch(`http://127.0.0.1:8000/api/emergency-contacts/${userId}`, {
            method: "GET",
            headers: {
                "Content-Type": "application/json",
                "Authorization": `Bearer ${localStorage.getItem("authToken")}`
            }
        });

        let result = await response.json();
        if (response.ok) {
            // Display the contacts
            console.log(result); // Replace this with your UI logic to display contacts
        } else {
            alert(result.detail || "Failed to fetch emergency contacts!");
        }
    } catch (error) {
        console.error("Error fetching emergency contacts:", error);
    }
}
