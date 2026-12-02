# Windows side panel quick start

1. Extract the whole ZIP. Install Python 3.14 for Windows with **Add Python to PATH**. Double-click **Start Extension Bridge.cmd**. First launch installs the pinned MCP dependencies in a user-local environment. Leave the terminal open and keep its session code private.
2. In Chrome open `chrome://extensions`, or in Edge open `edge://extensions`. Enable **Developer mode**, choose **Load unpacked** and select the **extension** folder. If upgrading, reload the extension from the updated folder. Pin and click its toolbar icon to open **Prepare a draft**. Use a browser with Chromium side panel support.
3. Open **Pair bridge & manage shared versions**, enter the code and click **Connect**. Enter a fictional label such as `rehearsal room`, an effective date and a short passage. Save and approve it. Use **Propose correction** with a later effective date to change it.
4. Click **Show versions**, check the versions to share, then select a website and enter a lowercase project name under **Website access**. Click **Share checked versions with site**. This replaces the selected versions of that label for that site/project. Codex and Claude Code have separate grants. See the [MCP configuration guide](../extension/README.md).
5. In the panel, choose the same site and project, type your question, set the effective date and turn on **Include approved memories**. Click **Find relevant memories**. Check individual passages. **Preview** shows the exact outgoing text and its UTF-8 byte count. With memory off it shows just your question.
6. Open the intended conversation, click **Enable composer access on this site** and confirm the browser permission. With the website tab active and its editor empty, choose **Insert into empty composer**. The provider can receive inserted text before submission. Review the draft on the website and send it yourself if desired. **Copy draft** remains available for manual paste.
7. To capture, enable **selected-text capture** for the selected destination. Highlight a short passage outside an editor and choose **Review highlighted text**. Choose a label and date, then approve before saving. Sharing the new source requires a separate grant. Changing site or project turns capture off.
8. **Remove composer access** withdraws browser permission. **Revoke this label for site** withdraws the memory grant. Approved forgetting removes all managed versions of a label. Copy and insertion revalidate the selected sources. Previously displayed drafts, clipboard contents and external copies have their own retention.

![Installed panel with fictional evidence and its exact outgoing draft](panel.png)

## Manual website acceptance test

Try each of ChatGPT, Claude, DeepSeek Chat and Gemini using fictional data. Sign in yourself if required. Check one relevant passage, exclude another, and verify the preview matches the inserted draft. Try again with an existing draft to confirm it is preserved. Test capture with a highlighted noneditable passage; reject the proposal and confirm the saved history stays unchanged. Record the browser version, hostname and any visible error. Submit only if you want the provider to receive the prompt. Authenticated conversations remain unverified.

## Optional encrypted storage

Stop the bridge before migration. Run the following in PowerShell from the extracted package. It creates a **new** current-user DPAPI-protected profile and leaves the original intact.

```powershell
$practice = Join-Path ([Environment]::GetFolderPath('UserProfile')) '.trace-mem-extension-fictional'
$protectedPractice = "$practice-protected"
python -m trace_mem.sealed_practice seal "$practice" "$protectedPractice"
& '.\Start Extension Bridge.cmd' --profile "$protectedPractice"
```

Pair again and point MCP configurations to the new client binding files. Review and grant access afresh. Database contents are encrypted between transactions. Local client bindings are separate credential files. The 32 MiB limit suits small fictional practice profiles. Same-user software can decrypt the data.

For backup, stop the bridge and copy `practice.dpapi` to private storage. Recover on the same Windows account with `python -m trace_mem.sealed_practice recover PATH_TO_BACKUP NEW_FOLDER`, then launch with `--profile NEW_FOLDER`. Recovery clears pending proposals and external grants. An older backup may contain subsequently forgotten facts. Review it before sharing. Existing plaintext profiles and backups remain under the owner's control.

[Measured results and limitations](results.md) · [Evaluation protocol](protocol.md)
