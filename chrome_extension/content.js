// ---------- AI PHISHING DETECTOR - DAY 19 ----------

console.log("AI Phishing Detector: Day 19 script loaded.");

// ---------- FUNCTION 1: Add the Analyze Button ----------
function addAnalyzeButton() {
  
  // Find the subject line
  let subjectLine = document.querySelector('h2[role="heading"]');
  
  if (!subjectLine) {
    subjectLine = document.querySelector('h2.hP');
  }

  // If an email is open
  if (subjectLine) {
    
    // Check if we already added the button
    let existingButton = document.querySelector('.analyze-btn');
    
    if (!existingButton) {
      
      // Create the button
      let btn = document.createElement('button');
      btn.textContent = 'Analyze';
      btn.className = 'analyze-btn';
      
      // Style the button
      btn.style.backgroundColor = '#1a73e8';
      btn.style.color = 'white';
      btn.style.border = 'none';
      btn.style.padding = '6px 12px';
      btn.style.borderRadius = '4px';
      btn.style.cursor = 'pointer';
      btn.style.marginLeft = '15px';
      btn.style.fontWeight = 'bold';
      btn.style.fontSize = '14px';
      
      // What happens on click
      btn.onclick = async function(e) {
        e.preventDefault();
        
        btn.textContent = 'Analyzing...';
        btn.disabled = true;

        // Extract sender
        let senderElement = document.querySelector('.gD');
        if (!senderElement) {
          senderElement = document.querySelector('span[email]');
        }
        
        let sender = "Unknown Sender";
        if (senderElement) {
          sender = senderElement.getAttribute('email');
        }

        // Extract subject
        let subject = subjectLine.textContent.trim();

        // Extract body
        let bodyElement = document.querySelector('.a3s.aiL');
        if (!bodyElement) {
          bodyElement = document.querySelector('.a3s');
        }
        
        let body = "No body found";
        if (bodyElement) {
          body = bodyElement.innerText;
        }

        // Prepare the data
        let payload = {
          sender: sender,
          subject: subject,
          body: body
        };

        // Send to the API
        try {
          let response = await fetch('https://localhost:5000/api/v1/analyze', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
          });

          let data = await response.json();

          // Show the banner (NEW in Day 19)
          showBanner(data.risk_score, data.explanation);

        } catch (error) {
          console.error("Error:", error);
          alert("Failed to connect to the API. Is the server running?");
        } finally {
          btn.textContent = 'Analyze';
          btn.disabled = false;
        }
      };

      subjectLine.parentElement.appendChild(btn);
    }
  }
}

// ---------- FUNCTION 2: Show the Color-Coded Banner ----------
function showBanner(riskScore, explanation) {
  
  // 1. Remove any existing banner
  let oldBanner = document.querySelector('.phishing-banner');
  if (oldBanner) {
    oldBanner.remove();
  }

  // 2. Create the banner container
  let banner = document.createElement('div');
  banner.className = 'phishing-banner';

  // 3. Choose the color based on the score
  if (riskScore <= 33) {
    banner.classList.add('banner-safe');
  } else if (riskScore <= 66) {
    banner.classList.add('banner-suspicious');
  } else {
    banner.classList.add('banner-dangerous');
  }

  // 4. Create the text
  let text = document.createElement('span');
  text.className = 'banner-text';
  text.textContent = "Risk Score: " + riskScore + "/100 — " + explanation;

  // 5. Create the close button
  let closeBtn = document.createElement('button');
  closeBtn.className = 'banner-close-btn';
  closeBtn.textContent = '×';
  
  closeBtn.onclick = function() {
    banner.remove();
  };

  // 6. Add text and close button to banner
  banner.appendChild(text);
  banner.appendChild(closeBtn);

  // 7. Add banner to the page
  document.body.appendChild(banner);
}

// ---------- START THE LOOP ----------
setInterval(addAnalyzeButton, 1000);