<?php
// Copy OUTSIDE public_html to fcc-private/config.php. Never commit secrets.
return [
    'enabled'=>false,
    'privacy_reviewed'=>false,
    'controller_name'=>'',
    'privacy_version'=>'',
    'allowed_origin'=>'https://YOUR-CONFIRMED-DOMAIN.example',
    'notification_email'=>'',
    'from_email'=>'', // A mailbox on your authenticated sending domain.
    'retention_days'=>30, // Operator must approve actual retention.
    'hash_key'=>'', // Generate: php -r "echo bin2hex(random_bytes(32));"
    'data_dir'=>__DIR__.'/data',
    'admissions_owner'=>'admissions',
    'crm_url'=>'', // Approved HTTPS webhook, not a browser endpoint.
    'crm_token'=>'',
];
