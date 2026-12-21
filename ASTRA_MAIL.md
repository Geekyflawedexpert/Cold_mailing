# Astra mail setup

For the existing IITB project, run `python3 astra_mail.py --iitb check` with python-dotenv installed. This reads local configuration from ~/Cold_mailing/backend/.env and uses SSO_EMAIL for login and sender and SSO_TOKEN for SMTP authentication. Keep --iitb for preview and send. Never commit the environment file. Use the manual settings below for other providers.

Use Python 3.9+ with the standard library. Run the script in Astra's own runtime. Configure these variables through its environment or secret manager, outside message data.

| Variable | Value |
|---|---|
| SMTP_HOST | Your provider's outbound hostname |
| SMTP_PORT | 587 for STARTTLS or 465 for implicit TLS |
| SMTP_USER | Full mailbox address |
| SMTP_AUTH | app-password or xoauth2 |
| ASTRA_TOKEN_ENV | Name of the existing secret variable, for example IMAP_TOKEN. Defaults to SMTP_TOKEN |
| ASTRA_RESUME | Optional absolute path to your chosen PDF |

Use a provider-approved SMTP app password or a current OAuth access token that permits SMTP. An IMAP-only credential or refresh token cannot be substituted. For expiring tokens have Astra's OAuth client supply a fresh access token before each invocation.

Run `python3 astra_mail.py check` to authenticate without sending. Then run `python3 astra_mail.py preview` and supply one JSON object on stdin, followed by EOF.

    {"to":"recipient@example.org","subject":"Quant research opportunities","body":"Hello, ...","attach_resume":false}

Register the script as a subprocess tool using an absolute script path. Pass the same JSON on stdin with the argument `send` for a user-directed send. Keep the mode and configuration outside the message body. A Python app can instead import `astra_mail.run("send", data)`. Start with your own address. An accepted result means the server took the message. If a connection drops during sending, check the mailbox before retrying to avoid duplicates.
