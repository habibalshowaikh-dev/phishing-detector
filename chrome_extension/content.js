// ---------- AI PHISHING DETECTOR - DAY 21 (DEBUG) ----------
console.log("AI Phishing Detector: Day 21 script loaded.");

let bannerTimer = null;

function addAnalyzeButton() {
  let subjectLine = document.querySelector('h2[role="heading"]');
  if (!subjectLine) {
    subjectLine = document.querySelector('h2.hP');
  }

  if (subjectLine) {
    let existingButton = document.querySelector('.analyze-btn');
    
    if (!existingButton) {
      
      let btn = document.createElement('button');
      btn.textContent = 'Analyze';
      btn.className = 'analyze-btn';
      
      btn.style.backgroundColor = '#1a73e8';
      btn.style.color = 'white';
      btn.style.border = 'none';
      btn.style.padding = '6px 12px';
      btn.style.borderRadius = '4px';
      btn.style.cursor = 'pointer';
      btn.style.marginLeft = '15px';
      btn.style.fontWeight = 'bold';
      btn.style.fontSize = '14px';
      
      btn.onclick = async function(e) {
        e.preventDefault();
        
        btn.classList.add('loading');
        btn.disabled = true;

        let senderElement = document.querySelector('.gD');
        if (!senderElement) { senderElement = document.querySelector('span[email]'); }
        let sender = senderElement ? senderElement.getAttribute('email') : "Unknown Sender";

        let subject = subjectLine.textContent.trim();

        let bodyElement = document.querySelector('.a3s.aiL');
        if (!bodyElement) { bodyElement = document.querySelector('.a3s'); }
        let body = bodyElement ? bodyElement.innerText : "No body found";

        let payload = { sender: sender, subject: subject, body: body };

        try {
          let response = await fetch('https://localhost:5000/api/v1/analyze', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
          });

          let data = await response.json();
          
          console.log("API Response received:", data);
          showBanner(data.risk_score, data.explanation);

        } catch (error) {
          console.error("Error:", error);
          alert("Failed to connect to the API. Is the server running?");
        } finally {
          btn.classList.remove('loading');
          btn.disabled = false;
        }
      };

      subjectLine.parentElement.appendChild(btn);
    }
  }
}

// ---------- THE BANNER (with Debug Logs) ----------
function showBanner(riskScore, explanation) {
  console.log("showBanner() called with score:", riskScore);
  
  // Remove old banner
  let oldBanner = document.querySelector('.phishing-banner');
  if (oldBanner) { 
    console.log("Removing an old banner.");
    oldBanner.remove(); 
  }
  
  if (bannerTimer) { clearTimeout(bannerTimer); }

  let banner = document.createElement('div');
  banner.className = 'phishing-banner';

  if (riskScore <= 33) {
    banner.classList.add('banner-safe');
  } else if (riskScore <= 66) {
    banner.classList.add('banner-suspicious');
  } else {
    banner.classList.add('banner-dangerous');
  }

  let text = document.createElement('span');
  text.className = 'banner-text';
  text.textContent = "Risk Score: " + riskScore + "/100 — " + explanation;

  let closeBtn = document.createElement('button');
  closeBtn.className = 'banner-close-btn';
  closeBtn.textContent = '×';
  closeBtn.onclick = function() {
    console.log("Close button clicked.");
    banner.remove();
    if (bannerTimer) { clearTimeout(bannerTimer); }
  };

  banner.appendChild(text);
  banner.appendChild(closeBtn);
  document.body.appendChild(banner);
  
  console.log("Banner added to the screen.");

  // Auto-hide after 10 seconds
  bannerTimer = setTimeout(function() {
    console.log("10 seconds passed. Removing banner.");
    banner.remove();
  }, 10000);
}

setInterval(addAnalyzeButton, 1000);