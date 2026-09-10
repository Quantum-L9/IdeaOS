Perfect. JSON structure is valid. Here's the proper AWS Secrets Manager command with PLACEHOLDER:

aws secretsmanager create-secret \
  --name openclaw-igorbot/gmail-oauth-credentials \
  --description "Gmail OAuth 2.0 credentials for IgorBot email/inbox skill" \
  --secret-string 'PLACEHOLDER' \
  --region us-east-2

Instructions:

1. Copy the full JSON content from your OAuth credentials file (the entire {"installed": {...}} structure).
2. Replace PLACEHOLDER with that full JSON content (keep it as a single-line string wrapped in single quotes).
3. Run the command in your terminal where AWS CLI is configured.

Example (with redacted real data):

aws secretsmanager create-secret \
  --name openclaw-igorbot/gmail-oauth-credentials \
  --description "Gmail OAuth 2.0 credentials for IgorBot email/inbox skill" \
  --secret-string '{"installed":{"client_id":"YOUR_CLIENT_ID","project_id":"YOUR_PROJECT","auth_uri":"https://accounts.google.com/o/oauth2/auth","token_uri":"https://oauth2.googleapis.com/token","auth_provider_x509_cert_url":"https://www.googleapis.com/oauth2/v1/certs","client_secret":"YOUR_SECRET","redirect_uris":["http://localhost"]}}' \
  --region us-east-2

To update an existing secret, use:

aws secretsmanager put-secret-value \
  --secret-id openclaw-igorbot/gmail-oauth-credentials \
  --secret-string 'PLACEHOLDER' \
  --region us-east-2