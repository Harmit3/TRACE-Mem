const openPractice = () => chrome.tabs.create({url:chrome.runtime.getURL("practice.html")});
chrome.action.onClicked.addListener(openPractice);
chrome.runtime.onInstalled.addListener(()=>{
  chrome.contextMenus.create({id:"review",title:"Review selection in TRACE-Mem",contexts:["selection"],
    documentUrlPatterns:["https://chatgpt.com/*","https://chat.deepseek.com/*","https://claude.ai/*","https://gemini.google.com/*"]});
});
chrome.contextMenus.onClicked.addListener(async info=>{
  if(info.menuItemId!=="review" || info.editable || !info.selectionText || info.selectionText.length>240)return;
  await chrome.storage.session.set({selection:info.selectionText,source:"selection:"+new URL(info.pageUrl).hostname});
  await openPractice();
});
