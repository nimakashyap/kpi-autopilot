# Sending the email every hour with Power Automate

This is one simple way to deliver the email. It needs a Microsoft 365 account with Power Automate, OneDrive for Business and Outlook. The flow itself is not included as a file, because an exported flow contains account and connection details.

## Before you start

`kpi_report.py` has to run every hour so that the HTML file is fresh. On a Windows computer, Task Scheduler can do this a few minutes before each hour. Save or copy the HTML file to a OneDrive folder.

The sample data ends on a fixed day, so in this demo the `--hour` value decides which numbers appear.

## The flow

1. **Create a scheduled cloud flow.** Set it to repeat every 1 hour.
2. **Add "Get file content"** (OneDrive for Business). Choose the HTML file.
3. **Add "Send an email (V2)"** (Office 365 Outlook).
   - To: the people who need the report
   - Subject: `Sales Revenue Analysis`
   - Body: switch to code view and insert the file content from step 2. If it arrives encoded, use this expression with the name of your own step: `base64ToString(body('Get_file_content')?['$content'])`
4. **Test it** by sending the email to yourself first.

## Good to know

- Send only when the data is new. A condition that checks the file's last modified time stops old numbers from going out again.
- Turn on failure notifications, so a missed hour is noticed.
- The report is 1,160 pixels wide, so it reads best on a computer.
- Keep the layout to tables and inline styles. Outlook ignores much of modern CSS.
