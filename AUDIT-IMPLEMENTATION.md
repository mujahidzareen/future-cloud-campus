# Future Cloud Campus: audit implementation

Source: WANI ENTERPRISES, *Future Cloud Campus Professional Website Audit*, 14 December 2026 (24 pages). Implementation review: 16 December 2026.

The audit says it relies on inherited observations and proposed architecture rather than fresh live/code testing. Its scores are judgement ratings, not measured conversion, accessibility or performance results. This update checks the actual repository and generated output. No claims of complete commercial launch readiness, verified accreditation, measured Core Web Vitals or independent accessibility certification are made.

## What changed

- Preserved the approved home hero byte-for-byte. Added academic/Quran programme choices and a four-step managed learning journey below it.
- Added an Academics overview, Quran primary navigation, AL-Huda identity within FCC, separate academic/Quran pricing enquiry panels, Hifz and Tafsir enquiry pathways, and clearer Quran course outcomes/teaching/review arrangements.
- Added a family learning hub and links from parent/progress pages. An external portal button appears only for a verified configured URL. No fake login, empty coming-soon route or public student records.
- Replaced invented/example people, testimonials and sample currency prices with teacher-matching guidance, feedback information and a quote journey. Verified, permissioned content can be enabled through configuration. Retained the user-supplied CEO name, Khawaja Tahir Shafiq Wani; used the FCC brand illustration until an approved portrait/message is supplied.
- Replaced the long preview booking wizard with a short adult enquiry form, progressive optional timing details, inline errors, retry-safe receipt flow and honest unavailable state. Contact has its own form and one page heading.
- Added optional PHP hosting intake with private SQLite storage, CSRF/origin checks, bounded input, required consent, honeypot, rate limits, transactional outbox, deduplication, notification/CRM retries and CLI operations. Starts disabled; configuration and approved privacy information are required. GitHub Pages does not execute PHP.
- Added fuller privacy, cookie, enrolment, cancellation, attendance, recording, safeguarding, complaints and accessibility guidance. These explain current operation and what must be confirmed; they are not operator-approved legal policies.
- Added consent preferences with optional measurement off by default, no third-party ad/analytics tags, generic event hooks only and no child/Quran-enrolment payloads. Added verified-only WhatsApp/social contacts and portal links.
- Added country-specific curriculum/time-zone planning context, keyboard focus improvements, responsive compact cards and reduced-motion support. Fixed missing topic illustrations on all Quran resource collection pages.
- Retained all 647 library entries / 643 original files and protected new-tab resource navigation. The single hosting ZIP reassembles and SHA-verifies all files locally, with no Drive or GitHub runtime resource dependency.

## Audit action matrix

| Audit item | Status in this update | Evidence / remaining dependency |
|---|---|---|
| P0.1 Official domain and commercial hosting | Package prepared; operator action | One complete hosting ZIP; real domain ownership, DNS, TLS and hosting account must be confirmed. GitHub remains review hosting. |
| P0.2 Trial/contact forms | Implemented, gated | Short forms + PHP service; validation/CSRF/idempotency integration tests. Live intake awaits approved privacy/contact and hosting configuration. |
| P0.3 CRM and WhatsApp | Adapter prepared; configuration pending | Private durable CRM webhook outbox + retries; verified-only WhatsApp link. Real CRM schema, credentials, owner and official number required. |
| P0.4 Approved fees | Pending commercial approval | Academic/Quran quote panels; no invented prices or unapproved USD35 reference. Config accepts complete approved prices. |
| P0.5 Verified staff | Pending evidence | No stock people represented as staff. Approved biographies/photos require permission and actual credentials. |
| P0.6 Authentic testimonials | Pending consent | Feedback journey replaces sample testimonials; approved real reviews supported by existing config. |
| P0.7 Legal and safeguarding | Guidance expanded; policy approval pending | Nine substantive guides. Controller, vendors, safeguarding lead, procedures and actual terms require approval. |
| P0.8 CEO/company accuracy | Partially confirmed | User-supplied CEO name retained; no invented portrait, quotation, corporate registration or unsupported WANI ownership claim. |
| P1.1 Clear hero/services | Implemented around protected hero | Two focused programme cards after unchanged hero; clean concise journey. |
| P1.2 Quran primary navigation | Implemented | Direct Quran header link, including mobile. |
| P1.3 AL-Huda integration | FCC internal pathway implemented | Quran identity/course pathways. External quranacademy.uk ownership/content unavailable for verification; no unverified redirect. |
| P1.4 Parent/student portal | Learning hub + verified URL gate | Real secure LMS URL/roles remain operator/system dependencies; no fabricated portal. |
| P1.5 Separate programme pricing | Implemented | Academic/Quran panels and distinct demo presets. Actual approved fees pending. |
| P1.6 Service/course pages | Implemented | Existing academic/course pages retained; academic overview + Hifz/Tafsir enquiry pages; Quran plan/outcomes/method/review sections. Availability confirmed separately. |
| P1.7 Progress/evaluations | Public journey implemented | Process roadmap, parent updates guidance and secure-records hub. Real evaluations/records require operational platform. |
| P1.8 Mobile navigation/CTA | Responsive implementation and checks | Retained touch menu, Home, compact nav, short form, cards, visible focus and reduced motion. See verification limits below. |
| P2.1 SEO | Implemented for current deployment | Canonicals, OG and sitemap retained; utility/guidance routes excluded where appropriate. Hosting export uses neutral metadata until domain configured. |
| P2.2 Analytics | Consent-aware hooks prepared | Default off, DNT/GPC respected; generic events only. No analytics vendor or ad conversion integration invented. |
| P2.3 Performance/resources | Asset correctness improved | Lightweight SVG illustrations, existing WebP/WOFF2 retained; full resource bytes verified in ZIP. No invented Lighthouse/real-user scores. |
| P2.4 Interaction consistency | Implemented | Existing motion system retained; scoped clean hover cards, motion pause and consent dialog. |
| P2.5 Accessibility/browser QA | Baseline implemented/tested | Labelled fields, one H1, visible focus, error association, dialog focus return, reduced motion, responsive layouts. Original publisher PDFs/videos may lack tagging/captions. Independent AT/device certification remains open. |
| P2.6 Security/backups/admin | Hosting baseline implemented | Private config/store, no public admin, rate limiting and queued delivery; CLI status/export/retry/purge, headers and setup/backup instructions. Operator must configure MFA, WAF, backups, restore and monitoring. |
| P2.7 Localised country pages | Useful planning content added | Curriculum and local-clock context; no unverified local-office/service availability claims. |
| P3.1 Referrals | Basic enquiry field | Referral code supported; incentive scheme and financial rules pending. |
| P3.2 Teacher recruitment | Future operational scope | Requires approved application criteria, staff owner, screening/privacy process and real endpoint. No empty careers route added. |
| P3.3 AI admissions | Future integration | Requires approved scope, knowledge sources, safety/privacy rules and vendor. No pretend chatbot. |
| P3.4 Reminders | Delivery foundations only | Durable outbox handles enquiry notifications; scheduling/reminder rules need real bookings and messaging provider. |
| P3.5 Executive dashboards | Future authenticated system | Private lead export/status supplied; real executive/finance/student dashboards require secure roles, data model and ERP/LMS integration. |
| P3.6 Skills expansion | Future approved offering | No invented programme, teacher availability or empty launch page. |

## Verification

Automated checks cover Python generation, JavaScript syntax, all local links and images/source sets on 95 pages, one H1 per page, unique IDs, absence of stale sample claims, no PHP source in GitHub static output, approval gates and unchanged hero SHA-256. Resource checks cover 643 originals, new-tab links and zero rendered Drive links.

PHP tests use isolated temporary storage, fictional adult test data and no outbound email or CRM requests. They exercise payload validation, consent, prepared persistence, idempotency, content deduplication, rate limiting/rollback, private-path enforcement, real HTTP availability/CSRF/origin/errors/body limits/receipts and notification retry exhaustion/recovery. Production delivery is not tested without operator credentials.

The hosting workflow verifies all original-resource hashes, all local package links, same-origin resource reader, archive integrity and direct extraction layout. BUILD-INFO.json and VERIFICATION.txt inside the generated ZIP record results. Automated checks and browser review are a baseline, not proof of all devices, assistive technologies or user journeys.

## Activation details still needed

Official controller/business contact, verified WhatsApp/social URLs, approved CEO portrait/message, staff bios/photos and parent testimonials with permission, actual academic/Quran fees/currency/class duration, approved policy wording, live hosting/domain and private server configuration, notification deliverability, authorised CRM mapping and secure LMS URL. See SERVER-SETUP.md. Never commit credentials or real student/admissions data.



## Official contact and resource update

The operator has supplied the current CEO name, +92 337 0186360, info@futurecloudcampus.com, info@alhudaquranacademy.uk, parents portal, ERP and Facebook/Instagram/Threads links. These contacts and links are now configured publicly. This does not activate an unconfigured enquiry backend or assert approval of legal policies, fees, staff portraits or testimonials.

The resource reader now uses individual small PDF page images, on-demand page text, WebP images and direct metadata-first MP4 playback. Full resource downloading occurs only on an explicit download action. PDF learning copies contain current support contacts; promotional contact strings are redacted while author/publisher/copyright notices are preserved. Original imports remain immutable in the source resource branch. RESOURCE-CONTACT-REPORT.json records changes and preserved notices. A 3–4 second initial display is a performance target, not a universal network guarantee.
