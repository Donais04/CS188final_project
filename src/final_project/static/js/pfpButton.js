
// Remove the green/red validation styling from an input once the user starts
// typing in it again.
function clearValidation(event) {
	event.target.classList.remove("is-invalid", "is-valid");
}

// Empty out every form inside a modal after the modal closes, so that the next
// time it opens it starts fresh.
//
// Bootstrap fires a "hidden.bs.modal" event on a modal once it has finished
// closing. Like every event listener, this function receives the event object,
// and event.target is the modal that just closed.
function resetModalForms(event) {
	for (const form of event.target.querySelectorAll("form")) {
		// reset() puts every input in the form back to its starting value.
		form.reset();
		// reset() doesn't know about Bootstrap's classes, so we remove them ourselves.
		for (const input of form.querySelectorAll(".is-valid, .is-invalid")) {
			input.classList.remove("is-valid", "is-invalid");
		}
	}
}


async function submitPFPForm(event) {
    console.log("submitPFPForm")
	event.preventDefault();
	const formData = {
		link: document.getElementById("pfpLink").value,
	};

	const reply = await postJson("/login", formData);
	if (reply === null) {
		alert("Could not reach the server. Please try again.");
		return;
	}

	if (!reply.response.ok) {
		alert("Failed: " + reply.result.message);
		return;
	}
}


function attachEventListeners() {
    console.log(document.getElementById("pfpForm"));
	document.getElementById("pfpForm")?.addEventListener("submit", submitPFPForm);

	for (const input of document.querySelectorAll("input")) {
		input.addEventListener("input", clearValidation);
	}

	for (const modal of document.querySelectorAll(".modal")) {
		modal.addEventListener("hidden.bs.modal", resetModalForms);
	}
}

function onReady(callback) {
	if (document.readyState === "loading") {
		document.addEventListener("DOMContentLoaded", callback);
	} else {
		callback();
	}
}

console.log("here");
onReady(attachEventListeners);
