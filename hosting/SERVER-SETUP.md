# Optional live enquiries on PHP hosting

The GitHub Pages website remains a review site with no live intake. The ZIP includes a PHP 8.2+ enquiry service for user-controlled hosting; it starts disabled. Website rendering itself remains static and needs no server runtime.

1. Upload the ZIP contents into `public_html` (or equivalent), including `api/` and `.htaccess`. Enable HTTPS. Require PHP extensions PDO SQLite, mbstring and cURL. Confirm your host supports private writable storage and outbound notification/CRM delivery.
2. Move `server-setup/` out of the public document root. Copy `config.example.php` to a sibling `fcc-private/config.php`, for example `/home/account/fcc-private/config.php`. Never put the private config or data directory in public_html. Set file permissions 600, private directories 700. The API refuses a config/data path inside its webroot.
3. Fill the actual legal controller, approved privacy version, retention, notification mailbox, authenticated sender mailbox and exact HTTPS origin (scheme + host; no path or trailing slash). Generate a fresh secret with `php -r 'echo bin2hex(random_bytes(32));'`. Use an absolute private `data_dir`. Add the authorised CRM webhook/token only if required. Keep all secrets outside GitHub.
4. Publish the approved privacy notice with controller/contact, processors, purposes, retention and rights. Review safeguarding, enrolment, cancellation and recording arrangements with the operator. Update `project-source/site_content.json` with approved public information, prices and verified contact links; then rebuild. Operator approval is required before setting `privacy_reviewed` and `enabled` to true.
5. On HTTPS, GET `/api/enquiries.php` must return ready=true. Submit a controlled test, confirm one SQLite record and outbox jobs, retry the same request and verify the same reference. Check email arrival and CRM record creation before using it commercially. A receipt means the enquiry was saved, not that an email arrived, a CRM delivery succeeded or a demo is booked.
6. Run the worker every minute from a private cron location, with an explicit config path:
   `FCC_PRIVATE_CONFIG=/home/account/fcc-private/config.php php /home/account/server-setup/worker.php`
   Cron must not log enquiry contents. The worker leases jobs, retries transient failures with backoff and marks a job failed after eight attempts. CRM uses an idempotency header; configure the receiver to honour it. PHP mail acceptance is not delivery confirmation. Verify domain SPF/DKIM/DMARC and host mail delivery independently.
7. Check delivery status with `php server-setup/admin.php status` and the same FCC_PRIVATE_CONFIG environment variable. After fixing a delivery issue use `retry-failed`. Export (CLI only) with `export` to a private protected JSONL file; it contains personal data. `purge` applies approved retention. No public admin dashboard or student login is included.
8. Restrict SSH/hosting access to authorised staff, use MFA, keep PHP patched, back up the private SQLite store with SQLite's online backup facility (or pause writes), encrypt backups and test restore. Apply the same retention/access rules to exports and backups. The website ZIP contains no real leads or secrets.

## Enquiry safeguards and limits

Server validation, bounded JSON, CSRF session, exact-origin validation, required adult consent, honeypot, eight new accepted leads per IP/hour, 15-minute identical-content deduplication, browser idempotency, transactional save/outbox and prepared SQL are included. The client retains form input on failure and requires a server receipt before reporting success. Direct student names, DOBs, files and card details are not requested. No public lead-read endpoint exists.

Shared-IP rate limiting can affect families on one connection. This baseline is not bot-proof: production WAF/rate limits, abuse monitoring, delivery monitoring, access controls and privacy/legal review remain the operator's responsibility. The generic CRM webhook is an integration adapter, not a completed integration with an unprovided vendor. Test against the approved vendor's schema.

Only generic optional interaction events are exposed after an explicit browser choice and configuration approval; no third-party tracker is installed. Do not send child or Quran-enrolment information to advertising platforms. The parent learning hub is an information page; a real verified portal URL may be configured, but a full LMS/ERP is a separate system.

## Subfolders and alternative servers

Relative website/API paths support a hosting subfolder. The allowed_origin remains the origin only; adjust cookie scope if your hosting setup requires it. Apache's .htaccess disables directory listing and adds basic security headers. Nginx/other servers require equivalent configuration and must deny web access to project-source, server-setup, private configuration and database files. GitHub Pages cannot execute PHP.
