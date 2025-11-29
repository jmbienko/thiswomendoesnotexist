// This Women Does Not Exist - Background Service Worker
// Handles extension lifecycle and messaging

chrome.runtime.onInstalled.addListener(() => {
  console.log('This Women Does Not Exist extension installed');
});

// Listen for messages from content script if needed
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.action === 'ping') {
    sendResponse({ status: 'ok' });
  }
  return true; // Keep message channel open for async response
});


