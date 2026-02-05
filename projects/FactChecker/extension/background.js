// Create context menu item
chrome.runtime.onInstalled.addListener(() => {
  chrome.contextMenus.create({
    id: 'factcheck-selection',
    title: 'Fact-check "%s"',
    contexts: ['selection']
  });
});

// Handle context menu click
chrome.contextMenus.onClicked.addListener((info, tab) => {
  if (info.menuItemId === 'factcheck-selection') {
    const selectedText = info.selectionText;
    
    // Store selected text and open popup
    chrome.storage.local.set({ pendingFactCheck: selectedText }, () => {
      chrome.action.openPopup();
    });
  }
});