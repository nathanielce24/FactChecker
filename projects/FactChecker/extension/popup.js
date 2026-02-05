const API_BASE = 'http://localhost:8080';

document.addEventListener('DOMContentLoaded', () => {
  const checkBtn = document.getElementById('check-btn');
  const checkSelectionBtn = document.getElementById('check-selection-btn');
  const input = document.getElementById('claim-input');
  const pipeline = document.getElementById('pipeline');
  const loading = document.getElementById('loading');
  const results = document.getElementById('results');
  const resultsContent = document.getElementById('results-content');
  const error = document.getElementById('error');

  // Check manually entered text
  checkBtn.addEventListener('click', async () => {
    const text = input.value.trim();
    if (!text) {
      showError('Please enter some text to fact-check');
      return;
    }
    await checkFacts(text);
  });

  // Check selected text from page
  checkSelectionBtn.addEventListener('click', async () => {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    
    chrome.scripting.executeScript({
      target: { tabId: tab.id },
      function: () => window.getSelection().toString()
    }, async (results) => {
      const selectedText = results[0]?.result?.trim();
      if (!selectedText) {
        showError('No text selected on the page');
        return;
      }
      input.value = selectedText;
      await checkFacts(selectedText);
    });
  });

  async function checkFacts(text) {
    showLoading();
    hideError();
    hideResults();

    const pipelineType = pipeline.value;
    const endpoint = pipelineType === 'gemini' ? 'gemini_query' : 'minicheck_query';

    try {
      const response = await fetch(
        `${API_BASE}/${endpoint}?text=${encodeURIComponent(text)}`,
        { method: 'POST' }
      );

      if (!response.ok) {
        throw new Error(`API error: ${response.status}`);
      }

      const data = await response.json();
      displayResults(data);
    } catch (err) {
      showError(`Failed to connect to FactChecker API. Make sure it's running on ${API_BASE}`);
      console.error(err);
    } finally {
      hideLoading();
    }
  }

  function displayResults(data) {
    resultsContent.innerHTML = '';

    const claims = data.claims || [];
    if (claims.length === 0) {
      resultsContent.innerHTML = '<p>No claims found to fact-check.</p>';
      showResults();
      return;
    }

    claims.forEach((claim, index) => {
      const div = document.createElement('div');
      div.className = 'claim-result';
      
      const verdictClass = (claim.verdict || 'unknown').toLowerCase().replace(' ', '_');
      
      div.innerHTML = `
        <div class="claim-text"><strong>Claim ${index + 1}:</strong> ${escapeHtml(claim.claim)}</div>
        <span class="verdict ${verdictClass}">${claim.verdict || 'Unknown'}</span>
        <div class="summary">${escapeHtml(claim.summary || '')}</div>
      `;
      
      resultsContent.appendChild(div);
    });

    showResults();
  }

  function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
  }

  function showLoading() {
    loading.classList.remove('hidden');
    checkBtn.disabled = true;
    checkSelectionBtn.disabled = true;
  }

  function hideLoading() {
    loading.classList.add('hidden');
    checkBtn.disabled = false;
    checkSelectionBtn.disabled = false;
  }

  function showResults() {
    results.classList.remove('hidden');
  }

  function hideResults() {
    results.classList.add('hidden');
  }

  function showError(message) {
    error.querySelector('.error-text').textContent = message;
    error.classList.remove('hidden');
  }

  function hideError() {
    error.classList.add('hidden');
  }
});