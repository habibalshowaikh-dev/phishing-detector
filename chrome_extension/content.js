// ---------- AI PHISHING DETECTOR - DAY 18 (SIMPLE VERSION) ----------

console.log("AI Phishing Detector: Day 18 script loaded.");

function addAnalyzeButton() {
  
  // 1. Find the subject line
  let subjectLine = document.querySelector('h2[role="heading"]');
  
  if (!subjectLine) {
    subjectLine = document.querySelector('h2.hP');
  }

  // 2. Check if we found the subject line and the button doesn't exist yet
  if (subjectLine) {
    
    let existingButton = document.querySelector('.analyze-btn');
    
    if (!existingButton) {
      
      // 3. Create the button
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
      
      // 4. What happens when you click
      btn.onclick = async function(e) {
        e.preventDefault();
        
        btn.textContent = 'Analyzing...';
        btn.disabled = true;

        // Extract data
        let subject = subjectLine.textContent.trim();
        
        let senderElement = document.querySelector('.gD');
        if (!senderElement) {
          senderElement = document.querySelector('span[email]');
        }
        
        let sender = "Unknown Sender";
        if (senderElement) {
          sender = senderElement.getAttribute('email');
        }

        let bodyElement = document.querySelector('.a3s.aiL');
        if (!bodyElement) {
          bodyElement = document.querySelector('.a3s');
        }
        
        let body = "No body found";
        if (bodyElement) {
          body = bodyElement.innerText;
        }

        // Prepare payload
        let payload = {
          sender: sender,
          subject: subject,
          body: body
        };

        // Send to API
        try {
          let response = await fetch('https://localhost:5000/api/v1/analyze', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
          });

          let data = await response.json();

          console.log("--- API RESPONSE ---");
          console.log("Risk Score:", data.risk_score);
          console.log("Explanation:", data.explanation);
          
          alert("Risk Score: " + data.risk_score + "/100\n\n" + data.explanation);

        } catch (error) {
          console.error("Error:", error);
          alert("Failed to connect to the API. Is the server running?");
        } finally {
          btn.textContent = 'Analyze';
          btn.disabled = false;
        }
      };

      // 5. Add the button to the screen
      subjectLine.parentElement.appendChild(btn);
    }
  }
}

// Check every second for new emails
setInterval(addAnalyzeButton, 1000);