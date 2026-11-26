# EmailJS setup: STRATTIQ booking emails

## Step 1. Logo
The logo is built into the email code. Nothing to upload.

## Step 2. Template 1: New booking (to you)
EmailJS > Email Templates > open **template_5gxv9pv**

Settings tab:
- Subject: `New discovery call: {{company}}, {{date}}`
- To Email: `{{to_email}}`
- From Name: `STRATTIQ Website`
- From Email: leave "Use Default Email Address" ticked
- Reply To: `{{reply_to}}`
- Bcc / Cc: leave empty

Content tab:
- Click **Edit Content > Code Editor**
- Delete everything, paste all of `1-new-booking-to-strattiq.html`
- Save

## Step 3. Template 2: Thank you (to the client)
Open **template_clihqu8**

Settings tab:
- Subject: `Your STRATTIQ discovery call is booked, {{first_name}}`
- To Email: `{{to_email}}`
- From Name: `STRATTIQ`
- From Email: leave "Use Default Email Address" ticked
- Reply To: `{{reply_to}}`

Content tab:
- **Edit Content > Code Editor**
- Paste all of `2-thank-you-to-client.html`
- Save

## Step 4. Security
- Account > Security: add `strattiq.com` (and `www.strattiq.com`) to the allowed domains
- Account > API Keys: generate a new **private key** (the old one was shared in chat). The website never uses it.

## Step 5. Test
Open strattiq.com/#book, make a test booking with your own email, and check both emails arrive.

## Variables the website sends
{{name}} {{first_name}} {{email}} {{phone}} {{company}}
{{meeting_type}} {{date}} {{time}} {{duration}} {{local_time}}
{{calendar_link}} {{to_email}} {{reply_to}}
