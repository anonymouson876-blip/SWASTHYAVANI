const translations = {
    te: {
        tag: "మీ ఆరోగ్య సమస్యను మీ భాషలో చెప్పండి",
        head: "మీ ఆరోగ్య సమస్య చెప్పండి",
        tap: "🎙️ మాట్లాడండి",
        placeholder: "ఉదా: నాకు జ్వరం మరియు తలనొప్పి ఉంది.",
        severity: "మీ లక్షణాలు ఎంత తీవ్రంగా ఉన్నాయి?",
        submit: "సురక్షిత మార్గదర్శకం పొందండి",
        empty: "దయచేసి మీ లక్షణాలు నమోదు చేయండి.",
        error: "Backend కనెక్ట్ కాలేదు.",
        working: "దయచేసి వేచి ఉండండి..."
    },
    hi: {
        tag: "अपनी स्वास्थ्य समस्या बताएं",
        head: "अपने लक्षण बताएं",
        tap: "🎙️ बोलें",
        placeholder: "मुझे बुखार और सिरदर्द है।",
        severity: "आपके लक्षण कितने गंभीर हैं?",
        submit: "सुरक्षित मार्गदर्शन प्राप्त करें",
        empty: "कृपया लक्षण दर्ज करें।",
        error: "Backend से कनेक्ट नहीं हुआ।",
        working: "कृपया प्रतीक्षा करें..."
    },
    en: {
        tag: "Describe your health concern",
        head: "Describe your symptoms",
        tap: "🎙️ Tap & Speak",
        placeholder: "I have fever and headache.",
        severity: "How severe are your symptoms?",
        submit: "Get Safe Guidance",
        empty: "Please enter your symptoms.",
        error: "Backend connection failed.",
        working: "Please wait..."
    }
};

const $ = id => document.getElementById(id);

let selectedLevel = "low";
let responseText = "";

function updateLanguage() {

    const lang = $("language").value;
    const t = translations[lang];

    $("tagline").textContent = t.tag;
    $("heading").textContent = t.head;
    $("mic").textContent = t.tap;
    $("symptoms").placeholder = t.placeholder;
    $("severityHeading").textContent = t.severity;
    $("submit").textContent = t.submit;
}

$("language").addEventListener("change", updateLanguage);

updateLanguage();

document.querySelectorAll(".level").forEach(button => {

    button.addEventListener("click", () => {

        selectedLevel = button.dataset.level;

        document.querySelectorAll(".level").forEach(btn => {
            btn.classList.remove("selected");
        });

        button.classList.add("selected");
    });
});


// Voice input

$("mic").addEventListener("click", () => {

    const SpeechRecognition =
        window.SpeechRecognition ||
        window.webkitSpeechRecognition;

    const lang = $("language").value;

    if (!SpeechRecognition) {
        $("micStatus").textContent =
            "Voice recognition unavailable. Please type symptoms.";
        return;
    }

    const recognition = new SpeechRecognition();

    recognition.lang = {
        te: "te-IN",
        hi: "hi-IN",
        en: "en-IN"
    }[lang];

    recognition.interimResults = false;

    $("micStatus").textContent = "Listening...";

    recognition.onresult = event => {

        const spokenText =
            event.results[0][0].transcript;

        $("symptoms").value =
            ($("symptoms").value + " " + spokenText).trim();
    };

    recognition.onerror = () => {
        $("micStatus").textContent =
            "Microphone error. Please try typing.";
    };

    recognition.start();
});


// Send symptoms to Python backend

$("submit").addEventListener("click", async () => {

    const lang = $("language").value;
    const symptoms = $("symptoms").value.trim();

    $("error").textContent = "";

    if (symptoms.length < 2) {

        $("error").textContent =
            translations[lang].empty;

        return;
    }

    $("submit").disabled = true;

    $("submit").textContent =
        translations[lang].working;

    try {

        const response = await fetch("/api/assess", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({

                language: lang,

                symptoms: symptoms,

                selected_level: selectedLevel
            })
        });

        if (!response.ok) {
            throw new Error("Backend error");
        }

        const data = await response.json();

        if (!data.accepted) {

            $("result").hidden = true;

            $("error").textContent = data.message;

            responseText = "";

            return;
        }


        $("resultTitle").textContent = data.title;

        $("message").textContent = data.message;

        $("disclaimer").textContent = data.disclaimer;

        $("result").hidden = false;

        responseText =
            data.title + ". " +
            data.message + " " +
            

        $("result").scrollIntoView({
            behavior: "smooth"
        });

    } catch (error) {

        $("error").textContent =
            translations[lang].error;

    } finally {

        $("submit").disabled = false;

        $("submit").textContent =
            translations[lang].submit;
    }
});


// Voice output


// Voice output

$("speak").addEventListener("click", () => {

    if (!window.speechSynthesis) {
        alert("Voice output is not supported.");
        return;
    }

    // Read actual displayed text
    const title = $("resultTitle").textContent.trim();
    const message = $("message").textContent.trim();

    // Disclaimer is intentionally excluded
    const textToSpeak = [title, message]
        .filter(text => text.length > 0)
        .join(". ");

    if (!textToSpeak) {
        return;
    }

    window.speechSynthesis.cancel();

    const speech = new SpeechSynthesisUtterance(textToSpeak);

    speech.lang = {
        te: "te-IN",
        hi: "hi-IN",
        en: "en-IN"
    }[$("language").value];

    speech.rate = 0.9;

    window.speechSynthesis.speak(speech);
});







let prescriptionURL = null;

$("prescriptionFile").addEventListener("change", event => {

    const file = event.target.files[0];

    if (!file) return;

    const allowedTypes = [
        "image/jpeg",
        "image/png",
        "image/webp",
        "application/pdf"
    ];

    if (!allowedTypes.includes(file.type)) {
        $("fileName").textContent =
            "Please select JPG, PNG, WEBP or PDF.";
        event.target.value = "";
        return;
    }

    if (file.size > 10 * 1024 * 1024) {
        $("fileName").textContent =
            "File size must be below 10 MB.";
        event.target.value = "";
        return;
    }

    if (prescriptionURL) {
        URL.revokeObjectURL(prescriptionURL);
    }

    prescriptionURL = URL.createObjectURL(file);

    $("fileName").textContent = file.name;

    $("prescriptionPreview").hidden = false;

    if (file.type === "application/pdf") {

        $("previewImage").hidden = true;

        $("previewPDF").hidden = false;

        $("previewPDF").src = prescriptionURL;

    } else {

        $("previewPDF").hidden = true;

        $("previewImage").hidden = false;

        $("previewImage").src = prescriptionURL;
    }
});

$("removePrescription").addEventListener("click", () => {

    if (prescriptionURL) {
        URL.revokeObjectURL(prescriptionURL);
        prescriptionURL = null;
    }

    $("prescriptionFile").value = "";

    $("fileName").textContent = "";

    $("prescriptionPreview").hidden = true;

    $("previewImage").src = "";

    $("previewPDF").src = "";
});
