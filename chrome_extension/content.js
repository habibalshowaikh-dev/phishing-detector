// ---------- AI PHISHING DETECTOR - DAY 16 (FIX) ----------
console.log("AI Phishing Detector: Searching for subject line...");

function addAnalyzeButton() {
    // 1. Find the email subject line (it's an h2 element in Gmail)
    let subjectLine = document.querySelector('h2.hP');

    // 2. If we found the subject line AND we haven't added the button yet
    if (subjectLine && !document.querySelector('.analyze-btn')) {
        
        // Create the button
        let btn = document.createElement('button');
        btn.textContent = 'Analyze';
        btn.className = 'analyze-btn';
        
        // Style it
        btn.style.backgroundColor = '#1a73e8';
        btn.style.color = 'white';
        btn.style.border = 'none';
        btn.style.padding = '6px 12px';
        btn.style.borderRadius = '4px';
        btn.style.cursor = 'pointer';
        btn.style.marginLeft = '15px';
        btn.style.fontWeight = 'bold';
        btn.style.fontSize = '14px';

        // Click test
        btn.onclick = function(e) {
            e.preventDefault();
            alert("Analyze button clicked! The email subject is: " + subjectLine.textContent);
        };

        // 3. Add the button right AFTER the subject line
        subjectLine.parentElement.appendChild(btn);
        console.log("Button added successfully!");
    }
}

// Check every second for new emails being opened
setInterval(addAnalyzeButton, 1000);