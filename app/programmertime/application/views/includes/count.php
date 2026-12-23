<?php
/*
 * Visitors, counted without cookies in Vidasi app's Care: only on the live site, not on anyone else's copy,
 * and never a page whose address holds a login or a confirmation code.
 */
if (($_SERVER['HTTP_HOST'] ?? '') === 'app.brunovidasi.com' && !preg_match('#/(login|confirm_email)/[^?]#i', $_SERVER['REQUEST_URI'] ?? '')) : ?>
<script defer src="https://app.vidasi.dev/count.js"></script>
<?php endif; ?>
