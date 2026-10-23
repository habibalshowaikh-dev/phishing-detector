// ---------- AI PHISHING DETECTOR - DAY 17 ----------
console.log("AI Phishing Detector: Day 17 script loaded.");

function addAnalyzeButton() {
  // Find the subject line (works for Arabic and English)
  let subjectLine = document.querySelector('h2[role="heading"]') || document.querySelector('h2.hP');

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
    
    // Click action: Extract data
    btn.onclick = function(e) {
      e.preventDefault();
      
      // 1. Extract Subject
      let subject = subjectLine.textContent.trim();

      // 2. Extract Sender (looks for the span with the email address)
      let senderElement = document.querySelector('.gD') || document.querySelector('span[email]');
      let sender = senderElement ? senderElement.getAttribute('email') : "Unknown Sender";

      // 3. Extract Body (looks for the main email body container)
      let bodyElement = document.querySelector('.a3s.aiL') || document.querySelector('.a3s');
      let body = bodyElement ? bodyElement.innerText : "No body found";

      // Log everything to the console
      console.log("--- EMAIL DATA EXTRACTED ---");
      console.log("Sender:", sender);
      console.log("Subject:", subject);
      console.log("Body:", body);
      console.log("----------------------------");

      // Alert for visual confirmation
      alert("Data extracted successfully! Check the Console (F12) to see the data.");
    };

    // Add button to page
    subjectLine.parentElement.appendChild(btn);
    console.log("Analyze button added.");
  }
}

// Check every second for new emails
setInterval(addAnalyzeButton, 1000);