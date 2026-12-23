<?php
// Simulated population for Bespin Nights and its sister test servers.
declare(strict_types=1);

$servers = json_decode(file_get_contents(__DIR__ . '/servers.json'), true);
$id = PHP_SAPI === 'cli' ? ($argv[1] ?? 'bespin-nights') : ($_GET['server'] ?? 'bespin-nights');
if (!is_string($id) || !isset($servers[$id])) {
    http_response_code(404);
    exit;
}
$s = $servers[$id];

function population(array $s, int $minute): int {
    $hour = ($minute % 86400) / 3600;
    return (int) round($s['mean'] + $s['swing'] * cos(($hour - $s['peakHour']) * M_PI / 12)
        + $s['wobble'] * sin($minute / 420));
}

// Sample ratio: some players have a second character online.
function accounts(array $s, int $characters): int {
    return (int) round($characters * $s['accountRatio']);
}

$now = time();
$minute = $now - $now % 60;
$online = population($s, $minute);
$peak = $online;
for ($i = 1; $i < 1440; ++$i) {
    $peak = max($peak, population($s, $minute - $i * 60));
}

header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
echo json_encode([
    'name' => $s['name'], 'engine' => $s['engine'], 'era' => $s['era'],
    'simulated' => true, 'online' => $online,
    'accounts' => accounts($s, $online), 'characters' => $online, 'peak' => $peak,
    'peakAccounts' => accounts($s, $peak),
    'peakWindowHours' => 24, 'updated' => gmdate('c', $minute)
]), "\n";
