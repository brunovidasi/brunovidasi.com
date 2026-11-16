<?php
$key   = 'jAcenxbIt4oVOQrcLr4KGviz';
$topic = 'kathmandu-umbrella-bruno-ehzegyyh';
$page  = 'https://www.kathmandu.com.au/products/travel-wherever-umbrella-black';
$state = sys_get_temp_dir() . '/kathmandu-umbrella-notified.txt';

if (($_GET['key'] ?? '') !== $key) { http_response_code(403); exit('Forbidden'); }

function notify($topic, $page, $message) {
    file_get_contents("https://ntfy.sh/$topic", false, stream_context_create([
        'http' => [
            'method'  => 'POST',
            'header'  => "Title: Kathmandu umbrella\r\nPriority: high\r\nTags: umbrella\r\nClick: $page",
            'content' => $message,
        ],
    ]));
}

if (isset($_GET['test'])) { notify($topic, $page, 'Test: notifications are working'); exit('Test sent'); }

$ch = curl_init($page . '.js');
curl_setopt_array($ch, [
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_FOLLOWLOCATION => true,
    CURLOPT_TIMEOUT        => 15,
    CURLOPT_USERAGENT      => 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36',
    CURLOPT_HTTPHEADER     => ['Accept: application/json'],
]);
$body   = curl_exec($ch);
$status = curl_getinfo($ch, CURLINFO_HTTP_CODE);
$error  = curl_error($ch);

$data = json_decode($body ?: '', true);

// Kathmandu rate-limits (429) at times; fail loudly so the cron logs it, and try again next run
if ($status !== 200 || !isset($data['available'])) {
    http_response_code(502);
    exit("Could not read product data. HTTP $status. $error " . htmlspecialchars(substr((string) $body, 0, 200)));
}

if (!$data['available']) {
    @unlink($state);
    exit('Sold out');
}

// Only notify once per restock, not on every cron run while it stays in stock
if (!file_exists($state)) {
    notify($topic, $page, 'Back in stock. Go now.');
    touch($state);
}

exit('IN STOCK');
